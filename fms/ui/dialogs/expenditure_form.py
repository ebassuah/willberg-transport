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


class ExpenditureForm(QDialog):
    def __init__(self, db, parent=None, expense=None):
        super().__init__(parent)
        self.db = db
        self.expense = expense
        self.setWindowTitle("Expenditure")

        layout = QFormLayout(self)

        self.expense_date = QDateEdit()
        self.expense_date.setCalendarPopup(True)
        self.expense_date.setDate(QDate.currentDate())
        self.amount = QDoubleSpinBox()
        self.amount.setRange(0, 1_000_000)
        self.amount.setDecimals(2)
        self.vendor = QLineEdit()
        self.notes = QTextEdit()
        self.vehicle = QComboBox()
        self.category = QLineEdit()
        self.fault_type = QLineEdit()

        self._load_vehicles()

        layout.addRow("Date", self.expense_date)
        layout.addRow("Amount", self.amount)
        layout.addRow("Vendor", self.vendor)
        layout.addRow("Vehicle", self.vehicle)
        layout.addRow("Category", self.category)
        layout.addRow("Type of Fault", self.fault_type)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if expense:
            self._populate(expense)

    def _load_vehicles(self):
        self.vehicle.addItem("Unassigned", None)
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for v in vehicles:
            self.vehicle.addItem(v["plate_number"], v["id"])

    def _populate(self, expense):
        if expense.get("expense_date"):
            self.expense_date.setDate(QDate.fromString(expense.get("expense_date"), "yyyy-MM-dd"))
        if expense.get("amount") is not None:
            self.amount.setValue(float(expense.get("amount")))
        self.vendor.setText(expense.get("vendor") or "")
        self.notes.setPlainText(expense.get("notes") or "")
        if expense.get("vehicle_id") is not None:
            index = self.vehicle.findData(expense.get("vehicle_id"))
            if index >= 0:
                self.vehicle.setCurrentIndex(index)
        self.category.setText(expense.get("category") or "")
        self.fault_type.setText(expense.get("fault_type") or "")

    def _validate(self):
        if self.amount.value() <= 0:
            QMessageBox.warning(self, "Invalid", "Amount must be greater than 0.")
            return
        self.accept()

    def payload(self):
        return {
            "expense_date": self.expense_date.date().toString("yyyy-MM-dd"),
            "amount": self.amount.value(),
            "vendor": self.vendor.text().strip(),
            "notes": self.notes.toPlainText().strip(),
            "vehicle_id": self.vehicle.currentData(),
            "category": self.category.text().strip(),
            "fault_type": self.fault_type.text().strip(),
        }
