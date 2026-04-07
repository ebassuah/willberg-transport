from fms.core.db import Database


class VehicleRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT v.*, d.name AS depot_name
            FROM vehicles v
            LEFT JOIN depots d ON d.id = v.depot_id
            ORDER BY v.plate_number
            """
        )

    def create(
        self,
        plate_number,
        make,
        model,
        year,
        depot_id,
        status,
        odometer_km,
        tank_capacity_liters,
        expected_km_per_liter,
        notes,
    ):
        self.db.execute(
            """
            INSERT INTO vehicles (
                plate_number, make, model, year, depot_id, status, odometer_km, odometer_updated_at,
                tank_capacity_liters, expected_km_per_liter, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'), ?, ?, ?)
            """,
            (
                plate_number,
                make,
                model,
                year,
                depot_id,
                status,
                odometer_km,
                tank_capacity_liters,
                expected_km_per_liter,
                notes,
            ),
        )

    def update(
        self,
        vehicle_id,
        plate_number,
        make,
        model,
        year,
        depot_id,
        status,
        odometer_km,
        tank_capacity_liters,
        expected_km_per_liter,
        notes,
    ):
        self.db.execute(
            """
            UPDATE vehicles
            SET plate_number = ?, make = ?, model = ?, year = ?, depot_id = ?, status = ?,
                odometer_km = ?, odometer_updated_at = datetime('now'),
                tank_capacity_liters = ?, expected_km_per_liter = ?, notes = ?
            WHERE id = ?
            """,
            (
                plate_number,
                make,
                model,
                year,
                depot_id,
                status,
                odometer_km,
                tank_capacity_liters,
                expected_km_per_liter,
                notes,
                vehicle_id,
            ),
        )

    def delete(self, vehicle_id):
        self.db.execute("DELETE FROM vehicles WHERE id = ?", (vehicle_id,))
