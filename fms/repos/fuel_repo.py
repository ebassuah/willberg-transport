from fms.core.db import Database


class FuelRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT f.*, v.plate_number
            FROM fuel_transactions f
            JOIN vehicles v ON v.id = f.vehicle_id
            ORDER BY f.transaction_datetime DESC
            """
        )

    def create(
        self,
        vehicle_id,
        transaction_datetime,
        liters,
        amount,
        vendor,
        location_text,
        odometer_km,
        created_by_user_id,
    ):
        self.db.execute(
            """
            INSERT INTO fuel_transactions (
                vehicle_id, transaction_datetime, liters, amount, vendor, location_text, odometer_km, created_by_user_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vehicle_id,
                transaction_datetime,
                liters,
                amount,
                vendor,
                location_text,
                odometer_km,
                created_by_user_id,
            ),
        )

    def update(
        self,
        fuel_id,
        vehicle_id,
        transaction_datetime,
        liters,
        amount,
        vendor,
        location_text,
        odometer_km,
    ):
        self.db.execute(
            """
            UPDATE fuel_transactions
            SET vehicle_id = ?, transaction_datetime = ?, liters = ?, amount = ?, vendor = ?,
                location_text = ?, odometer_km = ?
            WHERE id = ?
            """,
            (
                vehicle_id,
                transaction_datetime,
                liters,
                amount,
                vendor,
                location_text,
                odometer_km,
                fuel_id,
            ),
        )

    def delete(self, fuel_id):
        self.db.execute("DELETE FROM fuel_transactions WHERE id = ?", (fuel_id,))
