from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QComboBox,
    QTextEdit,
    QDoubleSpinBox,
    QDialogButtonBox,
    QMessageBox,
)

class WorkOrderForm(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Work Order")

        layout = QFormLayout(self)

        self.vehicle = QComboBox()
        self.status = QComboBox()
        self.status.addItems(["open", "in_progress", "waiting_parts", "done", "cancelled"])
        self.category = QComboBox()
        self.category.addItems(["preventive", "corrective"])
        self.description = QTextEdit()
        self.odometer = QDoubleSpinBox()
        self.odometer.setRange(0, 1_000_000)
        self.odometer.setDecimals(1)
        self.assigned_to = QComboBox()

        self._load_vehicles()
        self._load_users()

        layout.addRow("Vehicle", self.vehicle)
        layout.addRow("Status", self.status)
        layout.addRow("Category", self.category)
        layout.addRow("Description", self.description)
        layout.addRow("Odometer (km)", self.odometer)
        layout.addRow("Assigned To", self.assigned_to)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _load_vehicles(self):
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for vehicle in vehicles:
            self.vehicle.addItem(vehicle["plate_number"], vehicle["id"])

    def _load_users(self):
        self.assigned_to.addItem("Unassigned", None)
        users = self.db.query("SELECT id, full_name FROM users ORDER BY full_name")
        for user in users:
            self.assigned_to.addItem(user["full_name"], user["id"])

    def _validate(self):
        if self.vehicle.count() == 0:
            QMessageBox.warning(self, "No vehicles", "Create a vehicle before adding a work order.")
            return
        if not self.description.toPlainText().strip():
            QMessageBox.warning(self, "Missing", "Description is required.")
            return
        self.accept()

    def payload(self):
        user_id = None
        rows = self.db.query("SELECT id FROM users ORDER BY id LIMIT 1")
        if rows:
            user_id = rows[0]["id"]
        return {
            "vehicle_id": self.vehicle.currentData(),
            "status": self.status.currentText(),
            "category": self.category.currentText(),
            "description": self.description.toPlainText().strip(),
            "odometer_km": self.odometer.value(),
            "created_by_user_id": user_id,
            "assigned_to_user_id": self.assigned_to.currentData(),
        }
