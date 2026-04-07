from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QComboBox,
    QDoubleSpinBox,
    QDialogButtonBox,
    QMessageBox,
)

class TyreFitmentForm(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Fit Tyre")

        layout = QFormLayout(self)

        self.vehicle = QComboBox()
        self.position = QComboBox()
        self.position.addItems(["1DS", "1MS", "2DS", "2MS", "3DS", "3MS",
                                "4DS", "4MS", "5DS", "5MS", "6DS", "6MS",
                                "7DS", "7MS", "8DS", "8MS", "9DS", "9MS",
                                "10DS", "10MS"])
        self.odometer = QDoubleSpinBox()
        self.odometer.setRange(0, 1_000_000)
        self.odometer.setDecimals(1)

        self._load_vehicles()

        layout.addRow("Vehicle", self.vehicle)
        layout.addRow("Position", self.position)
        layout.addRow("Odometer (km)", self.odometer)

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

    def _validate(self):
        if self.vehicle.count() == 0:
            QMessageBox.warning(self, "No vehicles", "Create a vehicle before fitting a tyre.")
            return
        self.accept()

    def payload(self):
        user_id = None
        rows = self.db.query("SELECT id FROM users ORDER BY id LIMIT 1")
        if rows:
            user_id = rows[0]["id"]
        return {
            "vehicle_id": self.vehicle.currentData(),
            "axle_position": self.position.currentText(),
            "fitted_odometer_km": self.odometer.value(),
            "created_by_user_id": user_id,
        }
