from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QDateEdit,
    QComboBox,
    QCheckBox,
    QDialogButtonBox,
)
from PyQt6.QtCore import QDate


class DriverForm(QDialog):
    def __init__(self, db, parent=None, driver=None):
        super().__init__(parent)
        self.db = db
        self.driver = driver
        self.setWindowTitle("Driver")

        layout = QFormLayout(self)

        self.full_name = QLineEdit()
        self.phone = QLineEdit()
        self.license_number = QLineEdit()
        self.license_expiry = QDateEdit()
        self.license_expiry.setCalendarPopup(True)
        self.license_expiry.setDate(QDate.currentDate())
        self.vehicle = QComboBox()
        self.depot = QComboBox()
        self.is_active = QCheckBox()
        self.is_active.setChecked(True)

        self._load_depots()
        self._load_vehicles()

        layout.addRow("Full Name", self.full_name)
        layout.addRow("Phone", self.phone)
        layout.addRow("License Number", self.license_number)
        layout.addRow("License Expiry", self.license_expiry)
        layout.addRow("Truck Number", self.vehicle)
        layout.addRow("Depot", self.depot)
        layout.addRow("Active", self.is_active)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if driver:
            self._populate(driver)

    def _load_depots(self):
        depots = self.db.query("SELECT id, name FROM depots ORDER BY name")
        for depot in depots:
            self.depot.addItem(depot["name"], depot["id"])

    def _load_vehicles(self):
        self.vehicle.addItem("Unassigned", None)
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for vehicle in vehicles:
            self.vehicle.addItem(vehicle["plate_number"], vehicle["id"])

    def _populate(self, driver):
        self.full_name.setText(driver.get("full_name") or "")
        self.phone.setText(driver.get("phone") or "")
        self.license_number.setText(driver.get("license_number") or "")
        if driver.get("license_expiry_date"):
            self.license_expiry.setDate(QDate.fromString(driver.get("license_expiry_date"), "yyyy-MM-dd"))
        if driver.get("vehicle_id") is not None:
            index = self.vehicle.findData(driver.get("vehicle_id"))
            if index >= 0:
                self.vehicle.setCurrentIndex(index)
        if driver.get("depot_id"):
            index = self.depot.findData(driver.get("depot_id"))
            if index >= 0:
                self.depot.setCurrentIndex(index)
        self.is_active.setChecked(bool(driver.get("is_active", 1)))

    def payload(self):
        return {
            "full_name": self.full_name.text().strip(),
            "phone": self.phone.text().strip(),
            "license_number": self.license_number.text().strip(),
            "license_expiry_date": self.license_expiry.date().toString("yyyy-MM-dd"),
            "vehicle_id": self.vehicle.currentData(),
            "depot_id": self.depot.currentData(),
            "is_active": 1 if self.is_active.isChecked() else 0,
        }
