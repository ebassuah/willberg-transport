from fms.core.db import Database


class ExpenditureRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT e.*, v.plate_number AS vehicle_plate
            FROM expenditures e
            LEFT JOIN vehicles v ON v.id = e.vehicle_id
            ORDER BY e.expense_date DESC
            """
        )

    def create(self, expense_date, amount, vendor, notes, vehicle_id, category, fault_type):
        self.db.execute(
            """
            INSERT INTO expenditures (
                expense_date, amount, vendor, notes, vehicle_id, category, fault_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (expense_date, amount, vendor, notes, vehicle_id, category, fault_type),
        )

    def update(
        self,
        expense_id,
        expense_date,
        amount,
        vendor,
        notes,
        vehicle_id,
        category,
        fault_type,
    ):
        self.db.execute(
            """
            UPDATE expenditures
            SET expense_date = ?, amount = ?, vendor = ?, notes = ?, vehicle_id = ?,
                category = ?, fault_type = ?
            WHERE id = ?
            """,
            (expense_date, amount, vendor, notes, vehicle_id, category, fault_type, expense_id),
        )

    def delete(self, expense_id):
        self.db.execute("DELETE FROM expenditures WHERE id = ?", (expense_id,))
