from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QComboBox,
    QDateTimeEdit,
    QDoubleSpinBox,
    QLineEdit,
    QDialogButtonBox,
    QMessageBox,
)
from PyQt6.QtCore import QDateTime

from fms.core.settings import DEFAULT_USER_ID


class FuelForm(QDialog):
    def __init__(self, db, parent=None, fuel_tx=None):
        super().__init__(parent)
        self.db = db
        self.fuel_tx = fuel_tx
        self.setWindowTitle("Fuel Transaction")

        layout = QFormLayout(self)

        self.vehicle = QComboBox()
        self.datetime = QDateTimeEdit()
        self.datetime.setDateTime(QDateTime.currentDateTime())
        self.datetime.setCalendarPopup(True)
        self.liters = QDoubleSpinBox()
        self.liters.setRange(0, 1_000)
        self.liters.setDecimals(2)
        self.amount = QDoubleSpinBox()
        self.amount.setRange(0, 1_000_000)
        self.amount.setDecimals(2)
        self.vendor = QLineEdit()
        self.location = QLineEdit()
        self.odometer = QDoubleSpinBox()
        self.odometer.setRange(0, 1_000_000)
        self.odometer.setDecimals(1)

        self._load_vehicles()

        layout.addRow("Vehicle", self.vehicle)
        layout.addRow("Date/Time", self.datetime)
        layout.addRow("Liters", self.liters)
        layout.addRow("Amount", self.amount)
        layout.addRow("Vendor", self.vendor)
        layout.addRow("Location", self.location)
        layout.addRow("Odometer (km)", self.odometer)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if fuel_tx:
            self._populate(fuel_tx)

    def _load_vehicles(self):
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for vehicle in vehicles:
            self.vehicle.addItem(vehicle["plate_number"], vehicle["id"])

    def _validate(self):
        if self.vehicle.count() == 0:
            QMessageBox.warning(self, "No vehicles", "Create a vehicle before logging fuel.")
            return
        self.accept()

    def _populate(self, fuel_tx):
        if fuel_tx.get("vehicle_id") is not None:
            index = self.vehicle.findData(fuel_tx.get("vehicle_id"))
            if index >= 0:
                self.vehicle.setCurrentIndex(index)
        if fuel_tx.get("transaction_datetime"):
            dt = QDateTime.fromString(fuel_tx.get("transaction_datetime"), "yyyy-MM-dd HH:mm:ss")
            if dt.isValid():
                self.datetime.setDateTime(dt)
        if fuel_tx.get("liters") is not None:
            self.liters.setValue(float(fuel_tx.get("liters")))
        if fuel_tx.get("amount") is not None:
            self.amount.setValue(float(fuel_tx.get("amount")))
        self.vendor.setText(fuel_tx.get("vendor") or "")
        self.location.setText(fuel_tx.get("location_text") or "")
        if fuel_tx.get("odometer_km") is not None:
            self.odometer.setValue(float(fuel_tx.get("odometer_km")))

    def payload(self):
        user_id = None
        rows = self.db.query("SELECT id FROM users ORDER BY id LIMIT 1")
        if rows:
            user_id = rows[0]["id"]
        return {
            "vehicle_id": self.vehicle.currentData(),
            "transaction_datetime": self.datetime.dateTime().toString("yyyy-MM-dd HH:mm:ss"),
            "liters": self.liters.value(),
            "amount": self.amount.value(),
            "vendor": self.vendor.text().strip(),
            "location_text": self.location.text().strip(),
            "odometer_km": self.odometer.value(),
            "created_by_user_id": user_id,
        }
