from fms.core.db import Database


class TruckMovementRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT tm.*, v.plate_number AS vehicle_plate, d.full_name AS driver_name
            FROM truck_movements tm
            JOIN vehicles v ON v.id = tm.vehicle_id
            LEFT JOIN drivers d ON d.id = tm.driver_id
            ORDER BY tm.movement_date DESC
            """
        )

    def create(self, movement_date, vehicle_id, driver_id, origin, destination, odometer_km, notes):
        self.db.execute(
            """
            INSERT INTO truck_movements (
                movement_date, vehicle_id, driver_id, origin, destination, odometer_km, notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (movement_date, vehicle_id, driver_id, origin, destination, odometer_km, notes),
        )

    def update(
        self,
        movement_id,
        movement_date,
        vehicle_id,
        driver_id,
        origin,
        destination,
        odometer_km,
        notes,
    ):
        self.db.execute(
            """
            UPDATE truck_movements
            SET movement_date = ?, vehicle_id = ?, driver_id = ?, origin = ?, destination = ?,
                odometer_km = ?, notes = ?
            WHERE id = ?
            """,
            (movement_date, vehicle_id, driver_id, origin, destination, odometer_km, notes, movement_id),
        )

    def delete(self, movement_id):
        self.db.execute("DELETE FROM truck_movements WHERE id = ?", (movement_id,))
