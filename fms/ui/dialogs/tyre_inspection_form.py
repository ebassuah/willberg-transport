from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QDateEdit,
    QDoubleSpinBox,
    QComboBox,
    QTextEdit,
    QDialogButtonBox,
)
from PyQt6.QtCore import QDate


class TyreInspectionForm(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Tyre Inspection")

        layout = QFormLayout(self)

        self.inspection_date = QDateEdit()
        self.inspection_date.setDate(QDate.currentDate())
        self.inspection_date.setCalendarPopup(True)
        self.tread_depth = QDoubleSpinBox()
        self.tread_depth.setRange(0, 100)
        self.tread_depth.setDecimals(1)
        self.pressure = QDoubleSpinBox()
        self.pressure.setRange(0, 200)
        self.pressure.setDecimals(1)
        self.condition = QComboBox()
        self.condition.addItems(["ok", "warning", "critical"])
        self.notes = QTextEdit()

        layout.addRow("Inspection Date", self.inspection_date)
        layout.addRow("Tread Depth (mm)", self.tread_depth)
        layout.addRow("Pressure (psi)", self.pressure)
        layout.addRow("Condition", self.condition)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def payload(self):
        user_id = None
        rows = self.db.query("SELECT id FROM users ORDER BY id LIMIT 1")
        if rows:
            user_id = rows[0]["id"]
        return {
            "inspection_date": self.inspection_date.date().toString("yyyy-MM-dd"),
            "tread_depth_mm": self.tread_depth.value(),
            "pressure_psi": self.pressure.value(),
            "condition": self.condition.currentText(),
            "notes": self.notes.toPlainText().strip(),
            "created_by_user_id": user_id,
        }
