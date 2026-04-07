from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QComboBox,
    QLineEdit,
    QDateEdit,
    QTextEdit,
    QDialogButtonBox,
    QPushButton,
    QFileDialog,
    QHBoxLayout,
    QWidget,
)
from PyQt6.QtCore import QDate

from fms.core.settings import DEFAULT_USER_ID


class DocumentForm(QDialog):
    def __init__(self, db, parent=None, document=None):
        super().__init__(parent)
        self.db = db
        self.document = document
        self.setWindowTitle("Document")

        layout = QFormLayout(self)

        self.owner_type = QComboBox()
        self.owner_type.addItems(["vehicle", "company"])
        self.owner = QComboBox()
        self.doc_type = QComboBox()
        self.doc_type.addItems(["insurance", "roadworthy", "permit", "license", "other"])
        self.reference = QLineEdit()
        self.issue_date = QDateEdit()
        self.issue_date.setDate(QDate.currentDate())
        self.issue_date.setCalendarPopup(True)
        self.expiry_date = QDateEdit()
        self.expiry_date.setDate(QDate.currentDate())
        self.expiry_date.setCalendarPopup(True)
        self.file_path = QLineEdit()
        self.file_btn = QPushButton("Browse")
        self.notes = QTextEdit()

        self._load_vehicles()

        layout.addRow("Owner Type", self.owner_type)
        layout.addRow("Owner", self.owner)
        layout.addRow("Document Type", self.doc_type)
        layout.addRow("Reference", self.reference)
        layout.addRow("Issue Date", self.issue_date)
        layout.addRow("Expiry Date", self.expiry_date)
        file_row = QWidget()
        file_layout = QHBoxLayout(file_row)
        file_layout.setContentsMargins(0, 0, 0, 0)
        file_layout.addWidget(self.file_path)
        file_layout.addWidget(self.file_btn)
        layout.addRow("File", file_row)
        layout.addRow("Notes", self.notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

        self.owner_type.currentTextChanged.connect(self._load_vehicles)
        self.file_btn.clicked.connect(self._browse)

        if document:
            self._populate(document)

    def _load_vehicles(self):
        self.owner.clear()
        if self.owner_type.currentText() == "company":
            self.owner.addItem("Company", 0)
            return
        vehicles = self.db.query("SELECT id, plate_number FROM vehicles ORDER BY plate_number")
        for vehicle in vehicles:
            self.owner.addItem(vehicle["plate_number"], vehicle["id"])

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Document", "", "All Files (*.*)")
        if path:
            self.file_path.setText(path)

    def _populate(self, document):
        owner_type = document.get("owner_type") or "vehicle"
        index = self.owner_type.findText(owner_type)
        if index >= 0:
            self.owner_type.setCurrentIndex(index)
        self._load_vehicles()
        if document.get("owner_id") is not None:
            owner_index = self.owner.findData(document.get("owner_id"))
            if owner_index >= 0:
                self.owner.setCurrentIndex(owner_index)
        doc_type = document.get("doc_type") or "other"
        doc_index = self.doc_type.findText(doc_type)
        if doc_index >= 0:
            self.doc_type.setCurrentIndex(doc_index)
        self.reference.setText(document.get("reference_number") or "")
        if document.get("issue_date"):
            self.issue_date.setDate(QDate.fromString(document.get("issue_date"), "yyyy-MM-dd"))
        if document.get("expiry_date"):
            self.expiry_date.setDate(QDate.fromString(document.get("expiry_date"), "yyyy-MM-dd"))
        self.file_path.setText(document.get("file_path") or "")
        self.notes.setPlainText(document.get("notes") or "")

    def payload(self):
        expiry = self.expiry_date.date().toString("yyyy-MM-dd")
        status = "valid"
        if self.expiry_date.date() < QDate.currentDate():
            status = "expired"
        elif self.expiry_date.date() <= QDate.currentDate().addDays(30):
            status = "expiring"

        user_id = None
        rows = self.db.query("SELECT id FROM users ORDER BY id LIMIT 1")
        if rows:
            user_id = rows[0]["id"]

        return {
            "owner_type": self.owner_type.currentText(),
            "owner_id": self.owner.currentData(),
            "doc_type": self.doc_type.currentText(),
            "reference_number": self.reference.text().strip(),
            "issue_date": self.issue_date.date().toString("yyyy-MM-dd"),
            "expiry_date": expiry,
            "file_path": self.file_path.text().strip(),
            "status": status,
            "notes": self.notes.toPlainText().strip(),
            "created_by_user_id": user_id,
        }
