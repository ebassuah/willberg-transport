from fms.core.db import Database


class ServicePlanRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT sp.*, v.plate_number
            FROM service_plans sp
            JOIN vehicles v ON v.id = sp.vehicle_id
            WHERE sp.is_active = 1
            ORDER BY sp.next_due_date
            """
        )

    def create(
        self,
        vehicle_id,
        plan_name,
        interval_km,
        interval_days,
        last_service_date,
        last_service_odometer_km,
        next_due_date,
        next_due_odometer_km,
        is_active=1,
    ):
        self.db.execute(
            """
            INSERT INTO service_plans (
                vehicle_id, plan_name, interval_km, interval_days, last_service_date,
                last_service_odometer_km, next_due_date, next_due_odometer_km, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vehicle_id,
                plan_name,
                interval_km,
                interval_days,
                last_service_date,
                last_service_odometer_km,
                next_due_date,
                next_due_odometer_km,
                is_active,
            ),
        )

    def update_next_due(self, plan_id, next_due_date, next_due_odometer_km):
        self.db.execute(
            """
            UPDATE service_plans
            SET next_due_date = ?, next_due_odometer_km = ?
            WHERE id = ?
            """,
            (next_due_date, next_due_odometer_km, plan_id),
        )

    def update(
        self,
        plan_id,
        vehicle_id,
        plan_name,
        interval_km,
        interval_days,
        last_service_date,
        last_service_odometer_km,
        next_due_date,
        next_due_odometer_km,
        is_active,
    ):
        self.db.execute(
            """
            UPDATE service_plans
            SET vehicle_id = ?, plan_name = ?, interval_km = ?, interval_days = ?,
                last_service_date = ?, last_service_odometer_km = ?, next_due_date = ?,
                next_due_odometer_km = ?, is_active = ?
            WHERE id = ?
            """,
            (
                vehicle_id,
                plan_name,
                interval_km,
                interval_days,
                last_service_date,
                last_service_odometer_km,
                next_due_date,
                next_due_odometer_km,
                is_active,
                plan_id,
            ),
        )

    def delete(self, plan_id):
        self.db.execute("DELETE FROM service_plans WHERE id = ?", (plan_id,))
