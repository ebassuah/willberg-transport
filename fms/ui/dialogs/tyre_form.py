from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QLineEdit,
    QDoubleSpinBox,
    QComboBox,
    QTextEdit,
    QDialogButtonBox,
)


class TyreForm(QDialog):
    def __init__(self, parent=None, tyre=None):
        super().__init__(parent)
        self.tyre = tyre
        self.setWindowTitle("Tyre")

        layout = QFormLayout(self)

        self.tyre_code = QLineEdit()
        self.brand = QLineEdit()
        self.size = QLineEdit()
        self.serial = QLineEdit()
        self.purchase_date = QLineEdit()
        self.purchase_cost = QDoubleSpinBox()
        self.purchase_cost.setRange(0, 1_000_000)
        self.purchase_cost.setDecimals(2)
        self.vendor = QLineEdit()
        self.expected_life = QDoubleSpinBox()
        self.expected_life.setRange(0, 1_000_000)
        self.expected_life.setDecimals(1)
        self.status = QComboBox()
        self.status.addItems(["in_store", "fitted", "removed", "scrapped", "retread"])
        self.notes = QTextEdit()

        layout.addRow("Tyre Code", self.tyre_code)
        layout.addRow("Brand", self.brand)
        layout.addRow("Size", self.size)
        layout.addRow("Serial", self.serial)
        layout.addRow("Purchase Date (YYYY-MM-DD)", self.purchase_date)
        layout.addRow("Purchase Cost", self.purchase_cost)
        layout.addRow("Vendor", self.vendor)
        layout.addRow("Expected Life (km)", self.expected_life)
        layout.addRow("Status", self.status)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        if tyre:
            self._populate(tyre)

    def _populate(self, tyre):
        self.tyre_code.setText(tyre.get("tyre_code") or "")
        self.brand.setText(tyre.get("brand") or "")
        self.size.setText(tyre.get("size") or "")
        self.serial.setText(tyre.get("serial_number") or "")
        self.purchase_date.setText(tyre.get("purchase_date") or "")
        if tyre.get("purchase_cost"):
            self.purchase_cost.setValue(float(tyre.get("purchase_cost")))
        self.vendor.setText(tyre.get("vendor") or "")
        if tyre.get("expected_life_km"):
            self.expected_life.setValue(float(tyre.get("expected_life_km")))
        if tyre.get("status"):
            index = self.status.findText(tyre.get("status"))
            if index >= 0:
                self.status.setCurrentIndex(index)
        self.notes.setPlainText(tyre.get("notes") or "")

    def payload(self):
        return {
            "tyre_code": self.tyre_code.text().strip(),
            "brand": self.brand.text().strip(),
            "size": self.size.text().strip(),
            "serial_number": self.serial.text().strip(),
            "purchase_date": self.purchase_date.text().strip(),
            "purchase_cost": self.purchase_cost.value(),
            "vendor": self.vendor.text().strip(),
            "expected_life_km": self.expected_life.value(),
            "status": self.status.currentText(),
            "notes": self.notes.toPlainText().strip(),
        }