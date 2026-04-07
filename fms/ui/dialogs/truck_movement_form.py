from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QDateEdit,
    QComboBox,
    QLineEdit,
    QDoubleSpinBox,
    QTextEdit,
    QDialogButtonBox,
    QMessageBox,
)
from PyQt6.QtCore import QDate


class TruckMovementForm(QDialog):
    def __init__(self, db, parent=None, movement=None):
        super().__init__(parent)
        self.db = db
        self.movement = movement
        self.setWindowTitle("Truck Movement")

        layout = QFormLayout(self)

        self.movement_date = QDateEdit()
        self.movement_date.setCalendarPopup(True)
        self.movement_date.setDate(QDate.currentDate())
        self.vehicle = QComboBox()
        self.driver = QComboBox()
        self.origin = QLineEdit()
        self.destination = QLineEdit()
        self.odometer = QDoubleSpinBox()
        self.odometer.setRange(0, 1_000_000)
        self.odometer.setDecimals(1)
        self.notes = QTextEdit()

        self._load_vehicles()
        self._load_drivers()

        layout.addRow("Date", self.movement_date)
        layout.addRow("Vehicle", self.vehicle)
        layout.addRow("Driver", self.driver)
        layout.addRow("Origin", self.origin)
        layout.addRow("Destination", self.destination)
        layout.addRow("Odometer (km)", self.odometer)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if movement:
            self._populate(movement)

    def _load_vehicles(self):
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for vehicle in vehicles:
            self.vehicle.addItem(vehicle["plate_number"], vehicle["id"])

    def _load_drivers(self):
        self.driver.addItem("Unassigned", None)
        drivers = self.db.query("SELECT id, full_name FROM drivers ORDER BY full_name")
        for driver in drivers:
            self.driver.addItem(driver["full_name"], driver["id"])

    def _validate(self):
        if self.vehicle.count() == 0:
            QMessageBox.warning(self, "No vehicles", "Create a vehicle before logging movements.")
            return
        self.accept()

    def _populate(self, movement):
        if movement.get("movement_date"):
            self.movement_date.setDate(QDate.fromString(movement.get("movement_date"), "yyyy-MM-dd"))
        if movement.get("vehicle_id") is not None:
            index = self.vehicle.findData(movement.get("vehicle_id"))
            if index >= 0:
                self.vehicle.setCurrentIndex(index)
        if movement.get("driver_id") is not None:
            index = self.driver.findData(movement.get("driver_id"))
            if index >= 0:
                self.driver.setCurrentIndex(index)
        self.origin.setText(movement.get("origin") or "")
        self.destination.setText(movement.get("destination") or "")
        if movement.get("odometer_km") is not None:
            self.odometer.setValue(float(movement.get("odometer_km")))
        self.notes.setPlainText(movement.get("notes") or "")

    def payload(self):
        return {
            "movement_date": self.movement_date.date().toString("yyyy-MM-dd"),
            "vehicle_id": self.vehicle.currentData(),
            "driver_id": self.driver.currentData(),
            "origin": self.origin.text().strip(),
            "destination": self.destination.text().strip(),
            "odometer_km": self.odometer.value(),
            "notes": self.notes.toPlainText().strip(),
        }
