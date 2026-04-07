from fms.core.db import Database


class ExpenditureSummaryRepo:
    def __init__(self, db: Database):
        self.db = db

    def summary_by_truck(self):
        return self.db.query(
            """
            SELECT v.plate_number AS vehicle_plate, COALESCE(SUM(e.amount), 0) AS total_amount
            FROM vehicles v
            LEFT JOIN expenditures e ON e.vehicle_id = v.id
            GROUP BY v.id
            ORDER BY total_amount DESC
            """
        )
