from fms.core.db import Database


class DashboardService:
    def __init__(self, db: Database):
        self.db = db

    def kpis(self):
        vehicle_count = self._scalar("SELECT COUNT(*) FROM vehicles")
        active_count = self._scalar("SELECT COUNT(*) FROM vehicles WHERE status = 'active'")
        fuel_mtd = self._scalar(
            """
            SELECT COALESCE(SUM(amount), 0) FROM fuel_transactions
            WHERE date(transaction_datetime) >= date('now', 'start of month')
              AND date(transaction_datetime) <= date('now')
            """
        )
        overdue_services = self._scalar(
            """
            SELECT COUNT(*) FROM service_plans
            WHERE is_active = 1 AND next_due_date IS NOT NULL AND date(next_due_date) <= date('now')
            """
        )
        expiring_docs = self._scalar(
            """
            SELECT COUNT(*) FROM documents
            WHERE expiry_date IS NOT NULL AND date(expiry_date) BETWEEN date('now') AND date('now', '+30 days')
            """
        )
        expenditure_mtd = self._scalar(
            """
            SELECT COALESCE(SUM(amount), 0) FROM expenditures
            WHERE date(expense_date) >= date('now', 'start of month')
              AND date(expense_date) <= date('now')
            """
        )

        total_expenditure = self._scalar("SELECT COALESCE(SUM(amount), 0) FROM expenditures")
        per_vehicle = 0
        if vehicle_count:
            per_vehicle = round(total_expenditure / vehicle_count, 2)

        return {
            "vehicles": vehicle_count,
            "active": active_count,
            "fuel_mtd": fuel_mtd,
            "expenditure_mtd": expenditure_mtd,
            "expenditure_per_vehicle": per_vehicle,
            "overdue_services": overdue_services,
            "expiring_docs": expiring_docs,
        }

    def _scalar(self, sql: str):
        rows = self.db.query(sql)
        return rows[0][0] if rows else 0

    def fuel_cost_trend(self, days: int = 30):
        rows = self.db.query(
            """
            SELECT date(transaction_datetime) AS day, COALESCE(SUM(amount), 0) AS total
            FROM fuel_transactions
            WHERE date(transaction_datetime) >= date('now', ?)
            GROUP BY day
            ORDER BY day
            """,
            (f"-{days} days",),
        )
        return [(row["day"], row["total"]) for row in rows]

    def work_order_trend(self, days: int = 30):
        rows = self.db.query(
            """
            SELECT date(opened_at) AS day, COUNT(*) AS total
            FROM work_orders
            WHERE date(opened_at) >= date('now', ?)
            GROUP BY day
            ORDER BY day
            """,
            (f"-{days} days",),
        )
        return [(row["day"], row["total"]) for row in rows]

    def work_order_status_counts(self):
        rows = self.db.query(
            """
            SELECT status, COUNT(*) AS total
            FROM work_orders
            GROUP BY status
            ORDER BY status
            """
        )
        return [(row["status"], row["total"]) for row in rows]
