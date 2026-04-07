from fms.core.db import Database


class DriverRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT d.*, v.plate_number AS vehicle_plate
            FROM drivers d
            LEFT JOIN vehicles v ON v.id = d.vehicle_id
            ORDER BY d.full_name
            """
        )

    def create(
        self,
        full_name,
        phone,
        license_number,
        license_expiry_date,
        vehicle_id,
        depot_id,
        is_active,
    ):
        self.db.execute(
            """
            INSERT INTO drivers (
                full_name, phone, license_number, license_expiry_date, vehicle_id, depot_id, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (full_name, phone, license_number, license_expiry_date, vehicle_id, depot_id, is_active),
        )

    def update(
        self,
        driver_id,
        full_name,
        phone,
        license_number,
        license_expiry_date,
        vehicle_id,
        depot_id,
        is_active,
    ):
        self.db.execute(
            """
            UPDATE drivers
            SET full_name = ?, phone = ?, license_number = ?, license_expiry_date = ?,
                vehicle_id = ?, depot_id = ?, is_active = ?
            WHERE id = ?
            """,
            (
                full_name,
                phone,
                license_number,
                license_expiry_date,
                vehicle_id,
                depot_id,
                is_active,
                driver_id,
            ),
        )

    def delete(self, driver_id):
        self.db.execute("DELETE FROM drivers WHERE id = ?", (driver_id,))
