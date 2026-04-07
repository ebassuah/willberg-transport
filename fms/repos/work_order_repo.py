from fms.core.db import Database


class WorkOrderRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT wo.*, v.plate_number
            FROM work_orders wo
            JOIN vehicles v ON v.id = wo.vehicle_id
            ORDER BY wo.opened_at DESC
            """
        )

    def create(self, vehicle_id, status, category, description, odometer_km, created_by_user_id, assigned_to_user_id):
        self.db.execute(
            """
            INSERT INTO work_orders (
                vehicle_id, status, category, description, odometer_km, created_by_user_id, assigned_to_user_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (vehicle_id, status, category, description, odometer_km, created_by_user_id, assigned_to_user_id),
        )

    def close(self, work_order_id):
        self.db.execute(
            """
            UPDATE work_orders
            SET status = 'done', closed_at = datetime('now')
            WHERE id = ?
            """,
            (work_order_id,),
        )

    def delete(self, work_order_id):
        self.db.execute("DELETE FROM work_orders WHERE id = ?", (work_order_id,))
