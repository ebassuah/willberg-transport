from fms.core.db import Database


class NotificationRepo:
    def __init__(self, db: Database):
        self.db = db

    def list_recent(self, limit: int = 10):
        return self.db.query(
            """
            SELECT * FROM notifications
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        )

    def create(self, entity_type, entity_id, title, message, severity="info"):
        self.db.execute(
            """
            INSERT INTO notifications (entity_type, entity_id, title, message, severity)
            VALUES (?, ?, ?, ?, ?)
            """,
            (entity_type, entity_id, title, message, severity),
        )

    def has_open(self, entity_type, entity_id, title):
        rows = self.db.query(
            """
            SELECT id FROM notifications
            WHERE entity_type = ? AND entity_id = ? AND title = ? AND status = 'new'
            LIMIT 1
            """,
            (entity_type, entity_id, title),
        )
        return bool(rows)
