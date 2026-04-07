from datetime import date, datetime

from fms.repos.notification_repo import NotificationRepo
from fms.repos.document_repo import DocumentRepo


class NotificationsService:
    def __init__(self, db):
        self.db = db
        self.notifications = NotificationRepo(db)
        self.documents = DocumentRepo(db)

    def run_document_expiry_checks(self, today: date | None = None):
        if today is None:
            today = date.today()

        docs = self.documents.list()
        for doc in docs:
            expiry_raw = doc["expiry_date"]
            if not expiry_raw:
                continue
            try:
                expiry_date = datetime.strptime(expiry_raw, "%Y-%m-%d").date()
            except ValueError:
                continue
            days_to_expiry = (expiry_date - today).days
            vehicle_plate = doc["vehicle_plate"] if "vehicle_plate" in doc.keys() else None
            owner_label = vehicle_plate or doc["owner_type"]
            if days_to_expiry < 0:
                severity = "critical"
                title = "Document expired"
                message = f"{doc['doc_type']} expired for {owner_label}"
            elif days_to_expiry <= 30:
                severity = "warning" if days_to_expiry <= 7 else "info"
                title = "Document expiring"
                message = f"{doc['doc_type']} expires in {days_to_expiry} days"
            else:
                continue

            if not self.notifications.has_open("document", doc["id"], title):
                self.notifications.create("document", doc["id"], title, message, severity)

    def run_driver_license_checks(self, today: date | None = None):
        if today is None:
            today = date.today()

        drivers = self.db.query(
            """
            SELECT id, full_name, license_expiry_date
            FROM drivers
            WHERE is_active = 1 AND license_expiry_date IS NOT NULL
            """
        )
        for driver in drivers:
            expiry_raw = driver["license_expiry_date"]
            try:
                expiry_date = datetime.strptime(expiry_raw, "%Y-%m-%d").date()
            except ValueError:
                continue
            days_to_expiry = (expiry_date - today).days
            if days_to_expiry < 0:
                severity = "critical"
                title = "License expired"
                message = f"License expired for {driver['full_name']}"
            elif days_to_expiry <= 30:
                severity = "warning" if days_to_expiry <= 7 else "info"
                title = "License expiring"
                message = f"License expires in {days_to_expiry} days for {driver['full_name']}"
            else:
                continue

            if not self.notifications.has_open("driver", driver["id"], title):
                self.notifications.create("driver", driver["id"], title, message, severity)

    def run_service_due_checks(self, today: date | None = None):
        if today is None:
            today = date.today()

        plans = self.db.query(
            """
            SELECT sp.*, v.plate_number, v.odometer_km
            FROM service_plans sp
            JOIN vehicles v ON v.id = sp.vehicle_id
            WHERE sp.is_active = 1
            """
        )
        for plan in plans:
            due_by_date = False
            due_by_km = False
            if plan["next_due_date"]:
                try:
                    due_date = datetime.strptime(plan["next_due_date"], "%Y-%m-%d").date()
                    due_by_date = due_date <= today
                except ValueError:
                    due_by_date = False
            if plan["next_due_odometer_km"] is not None and plan["odometer_km"] is not None:
                due_by_km = float(plan["odometer_km"]) >= float(plan["next_due_odometer_km"])

            if due_by_date or due_by_km:
                title = "Service due"
                message = f"{plan['plan_name']} due for {plan['plate_number']}"
                if not self.notifications.has_open("service_plan", plan["id"], title):
                    self.notifications.create("service_plan", plan["id"], title, message, "warning")

    def run_checks(self):
        self.run_document_expiry_checks()
        self.run_driver_license_checks()
        self.run_service_due_checks()
