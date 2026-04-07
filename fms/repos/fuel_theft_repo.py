from datetime import datetime

from fms.core.db import Database


class FuelTheftRepo:
    DEFAULT_KM_PER_LITER = 3.0
    DEFAULT_TOLERANCE = 1.2
    DEFAULT_TANK_TOLERANCE = 1.05
    DEFAULT_MIN_KM_BETWEEN_FILLS = 30
    DEFAULT_MAX_KM_BETWEEN_FILLS = 1500
    DEFAULT_MAX_FILLS_PER_DAY = 2
    DEFAULT_AMOUNT_SPIKE_MULTIPLIER = 1.5
    DEFAULT_ODD_HOUR_START = 22
    DEFAULT_ODD_HOUR_END = 6
    DEFAULT_MIN_LITERS_FOR_SHORT_DISTANCE = 10
    DEFAULT_ROLLING_AVG_WINDOW = 5

    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT ft.*, v.plate_number AS vehicle_plate, d.full_name AS driver_name,
                   tx.transaction_datetime AS fuel_datetime, tx.odometer_km AS fuel_odometer
            FROM fuel_thefts ft
            LEFT JOIN vehicles v ON v.id = ft.vehicle_id
            LEFT JOIN drivers d ON d.id = ft.driver_id
            LEFT JOIN fuel_transactions tx ON tx.id = ft.fuel_transaction_id
            ORDER BY ft.incident_date DESC, ft.created_at DESC
            """
        )

    def create(
        self,
        incident_date,
        fuel_transaction_id,
        vehicle_id,
        driver_id,
        liters,
        amount,
        distance_km,
        expected_liters,
        location_text,
        notes,
        created_by_user_id,
    ):
        self.db.execute(
            """
            INSERT INTO fuel_thefts (
                incident_date, fuel_transaction_id, vehicle_id, driver_id, liters, amount,
                distance_km, expected_liters, location_text, notes, created_by_user_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incident_date,
                fuel_transaction_id,
                vehicle_id,
                driver_id,
                liters,
                amount,
                distance_km,
                expected_liters,
                location_text,
                notes,
                created_by_user_id,
            ),
        )

    def update(
        self,
        theft_id,
        incident_date,
        vehicle_id,
        driver_id,
        liters,
        amount,
        distance_km,
        expected_liters,
        location_text,
        notes,
    ):
        self.db.execute(
            """
            UPDATE fuel_thefts
            SET incident_date = ?, vehicle_id = ?, driver_id = ?, liters = ?, amount = ?,
                distance_km = ?, expected_liters = ?, location_text = ?, notes = ?
            WHERE id = ?
            """,
            (
                incident_date,
                vehicle_id,
                driver_id,
                liters,
                amount,
                distance_km,
                expected_liters,
                location_text,
                notes,
                theft_id,
            ),
        )

    def delete(self, theft_id):
        self.db.execute("DELETE FROM fuel_thefts WHERE id = ?", (theft_id,))

    def _first_user_id(self):
        rows = self.db.query("SELECT id FROM users ORDER BY id LIMIT 1")
        return rows[0]["id"] if rows else None

    def _already_logged(self, fuel_transaction_id):
        if fuel_transaction_id is None:
            return False
        rows = self.db.query(
            "SELECT 1 FROM fuel_thefts WHERE fuel_transaction_id = ? LIMIT 1",
            (fuel_transaction_id,),
        )
        return bool(rows)

    def detect_from_fuel_transactions(self) -> int:
        rows = self.db.query(
            """
            SELECT ft.id, ft.vehicle_id, ft.driver_id, ft.transaction_datetime, ft.liters,
                   ft.amount, ft.location_text, ft.odometer_km,
                   v.tank_capacity_liters, v.expected_km_per_liter
            FROM fuel_transactions ft
            LEFT JOIN vehicles v ON v.id = ft.vehicle_id
            WHERE ft.vehicle_id IS NOT NULL
            ORDER BY ft.vehicle_id, ft.transaction_datetime
            """
        )
        last_by_vehicle: dict[int, dict] = {}
        amount_history: dict[int, list[float]] = {}
        fills_by_day: dict[tuple[int, str], int] = {}
        inserted = 0

        for row in rows:
            vehicle_id = row["vehicle_id"] if "vehicle_id" in row.keys() else None
            if vehicle_id is None:
                continue

            fuel_tx_id = row["id"] if "id" in row.keys() else None
            if self._already_logged(fuel_tx_id):
                prev = last_by_vehicle.get(vehicle_id)
                if prev:
                    last_by_vehicle[vehicle_id] = row
                continue

            reasons: list[str] = []
            tx_dt_raw = row["transaction_datetime"] if "transaction_datetime" in row.keys() else ""
            tx_date = str(tx_dt_raw)[:10] if tx_dt_raw else ""
            tx_hour = None
            try:
                tx_hour = datetime.fromisoformat(str(tx_dt_raw)).hour
            except Exception:
                tx_hour = None

            liters = row["liters"] if "liters" in row.keys() and row["liters"] is not None else 0
            amount = row["amount"] if "amount" in row.keys() and row["amount"] is not None else 0
            odometer = row["odometer_km"] if "odometer_km" in row.keys() else None

            if odometer is None:
                reasons.append("Missing odometer reading.")

            if tx_hour is not None:
                if tx_hour >= self.DEFAULT_ODD_HOUR_START or tx_hour < self.DEFAULT_ODD_HOUR_END:
                    reasons.append("Refueled at odd hours.")

            day_key = (vehicle_id, tx_date)
            fills_by_day[day_key] = fills_by_day.get(day_key, 0) + 1
            if fills_by_day[day_key] > self.DEFAULT_MAX_FILLS_PER_DAY:
                reasons.append("Multiple refuels in a single day.")

            tank_capacity = row["tank_capacity_liters"] if "tank_capacity_liters" in row.keys() and row["tank_capacity_liters"] is not None else 0
            if tank_capacity > 0 and liters > tank_capacity * self.DEFAULT_TANK_TOLERANCE:
                reasons.append("Liters exceed tank capacity.")

            history = amount_history.setdefault(vehicle_id, [])
            if history:
                avg_amount = sum(history) / len(history)
                if avg_amount > 0 and amount > avg_amount * self.DEFAULT_AMOUNT_SPIKE_MULTIPLIER:
                    reasons.append("Amount unusually high for this vehicle.")
            history.append(amount)
            if len(history) > self.DEFAULT_ROLLING_AVG_WINDOW:
                history.pop(0)

            prev = last_by_vehicle.get(vehicle_id)
            last_by_vehicle[vehicle_id] = row
            distance = None
            expected_liters = None
            if prev:
                prev_odo = prev["odometer_km"] if "odometer_km" in prev.keys() else None
                curr_odo = odometer
                if prev_odo is not None and curr_odo is not None:
                    distance = curr_odo - prev_odo
                    if distance < 0:
                        reasons.append("Odometer decreased since last fill.")
                    elif distance < self.DEFAULT_MIN_KM_BETWEEN_FILLS and liters >= self.DEFAULT_MIN_LITERS_FOR_SHORT_DISTANCE:
                        reasons.append("Too many liters for a very short distance.")
                    elif distance > self.DEFAULT_MAX_KM_BETWEEN_FILLS:
                        reasons.append("Odometer jump is unusually large.")

                    km_per_liter = row["expected_km_per_liter"] if "expected_km_per_liter" in row.keys() and row["expected_km_per_liter"] is not None else self.DEFAULT_KM_PER_LITER
                    expected_liters = distance / km_per_liter if km_per_liter > 0 else 0
                    if expected_liters > 0 and liters > expected_liters * self.DEFAULT_TOLERANCE:
                        reasons.append(
                            "Liters exceed expected for distance "
                            f"(expected≈{expected_liters:.2f}, liters={liters:.2f})."
                        )

            if reasons:
                notes = "Auto-detected: " + " ".join(reasons)
                self.create(
                    tx_date or datetime.now().strftime("%Y-%m-%d"),
                    fuel_tx_id,
                    vehicle_id,
                    row["driver_id"] if "driver_id" in row.keys() else None,
                    liters,
                    amount,
                    distance,
                    expected_liters,
                    row["location_text"] if "location_text" in row.keys() else None,
                    notes,
                    self._first_user_id(),
                )
                inserted += 1

        return inserted
