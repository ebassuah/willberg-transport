from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QDateEdit,
    QDoubleSpinBox,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDialogButtonBox,
    QMessageBox,
)
from PyQt6.QtCore import QDate


class FuelTheftForm(QDialog):
    def __init__(self, db, parent=None, theft=None):
        super().__init__(parent)
        self.db = db
        self.theft = theft
        self.setWindowTitle("Fuel Theft")

        layout = QFormLayout(self)

        self.incident_date = QDateEdit()
        self.incident_date.setCalendarPopup(True)
        self.incident_date.setDate(QDate.currentDate())
        self.vehicle = QComboBox()
        self.driver = QComboBox()
        self.liters = QDoubleSpinBox()
        self.liters.setRange(0, 1_000_000)
        self.liters.setDecimals(2)
        self.amount = QDoubleSpinBox()
        self.amount.setRange(0, 1_000_000)
        self.amount.setDecimals(2)
        self.location = QLineEdit()
        self.notes = QTextEdit()

        self._load_vehicles()
        self._load_drivers()

        layout.addRow("Incident Date", self.incident_date)
        layout.addRow("Vehicle", self.vehicle)
        layout.addRow("Driver", self.driver)
        layout.addRow("Liters", self.liters)
        layout.addRow("Amount", self.amount)
        layout.addRow("Location", self.location)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if theft:
            self._populate(theft)

    def _load_vehicles(self):
        self.vehicle.addItem("Unassigned", None)
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for v in vehicles:
            self.vehicle.addItem(v["plate_number"], v["id"])

    def _load_drivers(self):
        self.driver.addItem("Unassigned", None)
        drivers = self.db.query("SELECT id, full_name FROM drivers ORDER BY full_name")
        for d in drivers:
            self.driver.addItem(d["full_name"], d["id"])

    def _populate(self, theft):
        if theft.get("incident_date"):
            self.incident_date.setDate(QDate.fromString(theft.get("incident_date"), "yyyy-MM-dd"))
        if theft.get("vehicle_id") is not None:
            index = self.vehicle.findData(theft.get("vehicle_id"))
            if index >= 0:
                self.vehicle.setCurrentIndex(index)
        if theft.get("driver_id") is not None:
            index = self.driver.findData(theft.get("driver_id"))
            if index >= 0:
                self.driver.setCurrentIndex(index)
        if theft.get("liters") is not None:
            self.liters.setValue(float(theft.get("liters")))
        if theft.get("amount") is not None:
            self.amount.setValue(float(theft.get("amount")))
        self.location.setText(theft.get("location_text") or "")
        self.notes.setPlainText(theft.get("notes") or "")

    def _validate(self):
        if self.amount.value() < 0 or self.liters.value() < 0:
            QMessageBox.warning(self, "Invalid", "Liters and amount must be 0 or more.")
            return
        self.accept()

    def _first_user_id(self):
        rows = self.db.query("SELECT id FROM users ORDER BY id LIMIT 1")
        return rows[0]["id"] if rows else None

    def payload(self):
        return {
            "incident_date": self.incident_date.date().toString("yyyy-MM-dd"),
            "fuel_transaction_id": self.theft.get("fuel_transaction_id") if self.theft else None,
            "vehicle_id": self.vehicle.currentData(),
            "driver_id": self.driver.currentData(),
            "liters": self.liters.value(),
            "amount": self.amount.value(),
            "distance_km": self.theft.get("distance_km") if self.theft else None,
            "expected_liters": self.theft.get("expected_liters") if self.theft else None,
            "location_text": self.location.text().strip(),
            "notes": self.notes.toPlainText().strip(),
            "created_by_user_id": self._first_user_id(),
        }
