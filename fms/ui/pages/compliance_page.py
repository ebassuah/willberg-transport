from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTreeView,
    QMessageBox,
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtCore import QSortFilterProxyModel, QRegularExpression

from fms.repos.document_repo import DocumentRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.document_form import DocumentForm
from fms.services.notifications_service import NotificationsService
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import QUrl
from pathlib import Path
from fms.ui.icon_loader import load_icon


class CompliancePage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = DocumentRepo(db)
        self.notifications_service = NotificationsService(db)

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.add_btn = QPushButton("Add Document")
        self.edit_btn = QPushButton("Edit Document")
        self.delete_btn = QPushButton("Delete Document")
        self.preview_btn = QPushButton("Open File")
        toolbar.addWidget(self.add_btn)
        toolbar.addWidget(self.edit_btn)
        toolbar.addWidget(self.delete_btn)
        toolbar.addWidget(self.preview_btn)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Owner", "owner_display"),
                ("Type", "doc_type"),
                ("Reference", "reference_number"),
                ("Issue", "issue_date"),
                ("Expiry", "expiry_date"),
                ("Status", "status"),
            ],
            [],
        )
        self.proxy = QSortFilterProxyModel(self)
        self.proxy.setSourceModel(self.model)
        self.proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.proxy.setFilterKeyColumn(-1)
        self.table.setModel(self.proxy)
        self.table.header().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.add_btn.clicked.connect(self.add_document)
        self.edit_btn.clicked.connect(self.edit_document)
        self.delete_btn.clicked.connect(self.delete_document)
        self.preview_btn.clicked.connect(self.open_document_file)

        self.refresh()

    def update_icons(self, theme: str):
        self.add_btn.setIcon(load_icon("add", theme))
        self.edit_btn.setIcon(load_icon("edit", theme))
        self.delete_btn.setIcon(load_icon("delete", theme))
        self.preview_btn.setIcon(load_icon("open", theme))

    def refresh(self):
        self.notifications_service.run_document_expiry_checks()
        rows = []
        for row in self.repo.list():
            item = dict(row)
            item["owner_display"] = item.get("vehicle_plate") or item.get("owner_type")
            rows.append(item)
        self.model.set_rows(rows)

    def apply_filter(self, text: str):
        self.proxy.setFilterFixedString(text)

    def select_row(self, row_index: int):
        if row_index is None:
            return
        source_index = self.model.index(row_index, 0)
        proxy_index = self.proxy.mapFromSource(source_index)
        if proxy_index.isValid():
            self.table.setCurrentIndex(proxy_index)
            self.table.scrollTo(proxy_index)

    def add_document(self):
        dialog = DocumentForm(self.db, self)
        if dialog.exec():
            self.repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def _selected(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a document first.")
            return None
        source_index = self.proxy.mapToSource(index)
        return self.model._rows[source_index.row()]

    def edit_document(self):
        row = self._selected()
        if not row:
            return
        dialog = DocumentForm(self.db, self, row)
        if dialog.exec():
            payload = dialog.payload()
            self.repo.update(row["id"], **payload)
            self.refresh()
            self.data_changed.emit()

    def delete_document(self):
        row = self._selected()
        if not row:
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected document?")
        if confirm == QMessageBox.StandardButton.Yes:
            self.repo.delete(row["id"])
            self.refresh()
            self.data_changed.emit()

    def open_document_file(self):
        row = self._selected()
        if not row:
            return
        path = row.get("file_path")
        if not path:
            QMessageBox.information(self, "No file", "No file path saved for this document.")
            return
        if not Path(path).exists():
            QMessageBox.information(self, "Missing file", "The saved file path does not exist.")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))
