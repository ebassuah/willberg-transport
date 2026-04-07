from fms.core.db import Database


class DocumentRepo:
    def __init__(self, db: Database):
        self.db = db

    def list(self):
        return self.db.query(
            """
            SELECT d.*, v.plate_number AS vehicle_plate
            FROM documents d
            LEFT JOIN vehicles v ON v.id = d.owner_id AND d.owner_type = 'vehicle'
            ORDER BY d.expiry_date
            """
        )

    def create(
        self,
        owner_type,
        owner_id,
        doc_type,
        reference_number,
        issue_date,
        expiry_date,
        file_path,
        status,
        notes,
        created_by_user_id,
    ):
        self.db.execute(
            """
            INSERT INTO documents (
                owner_type, owner_id, doc_type, reference_number, issue_date,
                expiry_date, file_path, status, notes, created_by_user_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                owner_type,
                owner_id,
                doc_type,
                reference_number,
                issue_date,
                expiry_date,
                file_path,
                status,
                notes,
                created_by_user_id,
            ),
        )

    def update_status(self, doc_id, status):
        self.db.execute("UPDATE documents SET status = ? WHERE id = ?", (status, doc_id))

    def update(
        self,
        doc_id,
        owner_type,
        owner_id,
        doc_type,
        reference_number,
        issue_date,
        expiry_date,
        file_path,
        status,
        notes,
    ):
        self.db.execute(
            """
            UPDATE documents
            SET owner_type = ?, owner_id = ?, doc_type = ?, reference_number = ?, issue_date = ?,
                expiry_date = ?, file_path = ?, status = ?, notes = ?
            WHERE id = ?
            """,
            (
                owner_type,
                owner_id,
                doc_type,
                reference_number,
                issue_date,
                expiry_date,
                file_path,
                status,
                notes,
                doc_id,
            ),
        )

    def delete(self, doc_id):
        self.db.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
