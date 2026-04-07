from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QComboBox,
    QDoubleSpinBox,
    QTextEdit,
    QDialogButtonBox,
)


class VehicleForm(QDialog):
    def __init__(self, db, parent=None, vehicle=None):
        super().__init__(parent)
        self.db = db
        self.vehicle = vehicle
        self.setWindowTitle("Vehicle")

        layout = QFormLayout(self)

        self.plate = QLineEdit()
        self.make = QLineEdit()
        self.model = QLineEdit()
        self.year = QSpinBox()
        self.year.setRange(1900, 2100)
        self.status = QComboBox()
        self.status.addItems(["active", "in_service", "out_of_service", "retired"])
        self.depot = QComboBox()
        self.odometer = QDoubleSpinBox()
        self.odometer.setRange(0, 1_000_000)
        self.odometer.setDecimals(1)
        self.tank_capacity = QDoubleSpinBox()
        self.tank_capacity.setRange(0, 10_000)
        self.tank_capacity.setDecimals(1)
        self.expected_kpl = QDoubleSpinBox()
        self.expected_kpl.setRange(0, 100)
        self.expected_kpl.setDecimals(2)
        self.notes = QTextEdit()

        self._load_depots()

        layout.addRow("Plate Number", self.plate)
        layout.addRow("Make", self.make)
        layout.addRow("Model", self.model)
        layout.addRow("Year", self.year)
        layout.addRow("Status", self.status)
        layout.addRow("Depot", self.depot)
        layout.addRow("Odometer (km)", self.odometer)
        layout.addRow("Tank Capacity (L)", self.tank_capacity)
        layout.addRow("Expected Km/L", self.expected_kpl)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if vehicle:
            self._populate(vehicle)

    def _load_depots(self):
        depots = self.db.query("SELECT id, name FROM depots ORDER BY name")
        for depot in depots:
            self.depot.addItem(depot["name"], depot["id"])

    def _populate(self, vehicle):
        self.plate.setText(vehicle.get("plate_number") or "")
        self.make.setText(vehicle.get("make") or "")
        self.model.setText(vehicle.get("model") or "")
        if vehicle.get("year"):
            self.year.setValue(int(vehicle.get("year")))
        if vehicle.get("status"):
            index = self.status.findText(vehicle.get("status"))
            if index >= 0:
                self.status.setCurrentIndex(index)
        if vehicle.get("depot_id"):
            index = self.depot.findData(vehicle.get("depot_id"))
            if index >= 0:
                self.depot.setCurrentIndex(index)
        if vehicle.get("odometer_km"):
            self.odometer.setValue(float(vehicle.get("odometer_km")))
        if vehicle.get("tank_capacity_liters"):
            self.tank_capacity.setValue(float(vehicle.get("tank_capacity_liters")))
        if vehicle.get("expected_km_per_liter"):
            self.expected_kpl.setValue(float(vehicle.get("expected_km_per_liter")))
        self.notes.setPlainText(vehicle.get("notes") or "")

    def payload(self):
        return {
            "plate_number": self.plate.text().strip(),
            "make": self.make.text().strip(),
            "model": self.model.text().strip(),
            "year": self.year.value(),
            "depot_id": self.depot.currentData(),
            "status": self.status.currentText(),
            "odometer_km": self.odometer.value(),
            "tank_capacity_liters": self.tank_capacity.value(),
            "expected_km_per_liter": self.expected_kpl.value(),
            "notes": self.notes.toPlainText().strip(),
        }
