from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QComboBox,
    QLineEdit,
    QDoubleSpinBox,
    QSpinBox,
    QDateEdit,
    QDialogButtonBox,
    QMessageBox,
    QCheckBox,
)
from PyQt6.QtCore import QDate


class ServicePlanForm(QDialog):
    def __init__(self, db, parent=None, plan=None):
        super().__init__(parent)
        self.db = db
        self.plan = plan
        self.setWindowTitle("Service Plan")

        layout = QFormLayout(self)

        self.vehicle = QComboBox()
        self.plan_name = QLineEdit()
        self.interval_km = QDoubleSpinBox()
        self.interval_km.setRange(0, 1_000_000)
        self.interval_km.setDecimals(1)
        self.interval_days = QSpinBox()
        self.interval_days.setRange(0, 3650)
        self.last_service_date = QDateEdit()
        self.last_service_date.setDate(QDate.currentDate())
        self.last_service_date.setCalendarPopup(True)
        self.last_service_odometer = QDoubleSpinBox()
        self.last_service_odometer.setRange(0, 1_000_000)
        self.last_service_odometer.setDecimals(1)
        self.next_due_date = QDateEdit()
        self.next_due_date.setDate(QDate.currentDate())
        self.next_due_date.setCalendarPopup(True)
        self.next_due_odometer = QDoubleSpinBox()
        self.next_due_odometer.setRange(0, 1_000_000)
        self.next_due_odometer.setDecimals(1)
        self.is_active = QCheckBox()
        self.is_active.setChecked(True)

        self._load_vehicles()

        layout.addRow("Vehicle", self.vehicle)
        layout.addRow("Plan Name", self.plan_name)
        layout.addRow("Interval (km)", self.interval_km)
        layout.addRow("Interval (days)", self.interval_days)
        layout.addRow("Last Service Date", self.last_service_date)
        layout.addRow("Last Service Odometer", self.last_service_odometer)
        layout.addRow("Next Due Date", self.next_due_date)
        layout.addRow("Next Due Odometer", self.next_due_odometer)
        layout.addRow("Active", self.is_active)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if plan:
            self._populate(plan)

    def _load_vehicles(self):
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for vehicle in vehicles:
            self.vehicle.addItem(vehicle["plate_number"], vehicle["id"])

    def _validate(self):
        if self.vehicle.count() == 0:
            QMessageBox.warning(self, "No vehicles", "Create a vehicle before adding a service plan.")
            return
        if not self.plan_name.text().strip():
            QMessageBox.warning(self, "Missing", "Plan name is required.")
            return
        self.accept()

    def _populate(self, plan):
        if plan.get("vehicle_id") is not None:
            index = self.vehicle.findData(plan.get("vehicle_id"))
            if index >= 0:
                self.vehicle.setCurrentIndex(index)
        self.plan_name.setText(plan.get("plan_name") or "")
        if plan.get("interval_km") is not None:
            self.interval_km.setValue(float(plan.get("interval_km")))
        if plan.get("interval_days") is not None:
            self.interval_days.setValue(int(plan.get("interval_days")))
        if plan.get("last_service_date"):
            self.last_service_date.setDate(QDate.fromString(plan.get("last_service_date"), "yyyy-MM-dd"))
        if plan.get("last_service_odometer_km") is not None:
            self.last_service_odometer.setValue(float(plan.get("last_service_odometer_km")))
        if plan.get("next_due_date"):
            self.next_due_date.setDate(QDate.fromString(plan.get("next_due_date"), "yyyy-MM-dd"))
        if plan.get("next_due_odometer_km") is not None:
            self.next_due_odometer.setValue(float(plan.get("next_due_odometer_km")))
        self.is_active.setChecked(bool(plan.get("is_active", 1)))

    def payload(self):
        interval_km = self.interval_km.value() or None
        interval_days = self.interval_days.value() or None
        last_service_date = self.last_service_date.date()
        last_service_odometer = self.last_service_odometer.value()
        next_due_date = self.next_due_date.date()
        next_due_odometer = self.next_due_odometer.value()

        if interval_days and last_service_date.isValid():
            next_due_date = last_service_date.addDays(interval_days)
        if interval_km and last_service_odometer:
            next_due_odometer = last_service_odometer + interval_km

        return {
            "vehicle_id": self.vehicle.currentData(),
            "plan_name": self.plan_name.text().strip(),
            "interval_km": interval_km,
            "interval_days": interval_days,
            "last_service_date": last_service_date.toString("yyyy-MM-dd"),
            "last_service_odometer_km": last_service_odometer,
            "next_due_date": next_due_date.toString("yyyy-MM-dd"),
            "next_due_odometer_km": next_due_odometer,
            "is_active": 1 if self.is_active.isChecked() else 0,
        }
