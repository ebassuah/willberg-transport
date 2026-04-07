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

from fms.repos.fuel_repo import FuelRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.fuel_form import FuelForm
from fms.ui.icon_loader import load_icon


class FuelPage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = FuelRepo(db)

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.add_btn = QPushButton("Add Fuel Transaction")
        self.edit_btn = QPushButton("Edit Transaction")
        self.delete_btn = QPushButton("Delete Transaction")
        toolbar.addWidget(self.add_btn)
        toolbar.addWidget(self.edit_btn)
        toolbar.addWidget(self.delete_btn)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Date", "transaction_datetime"),
                ("Vehicle", "plate_number"),
                ("Liters", "liters"),
                ("Amount", "amount"),
                ("Odometer", "odometer_km"),
                ("Vendor", "vendor"),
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

        self.add_btn.clicked.connect(self.add_fuel)
        self.edit_btn.clicked.connect(self.edit_fuel)
        self.delete_btn.clicked.connect(self.delete_fuel)

        self.refresh()

    def update_icons(self, theme: str):
        self.add_btn.setIcon(load_icon("add", theme))
        self.edit_btn.setIcon(load_icon("edit", theme))
        self.delete_btn.setIcon(load_icon("delete", theme))

    def refresh(self):
        rows = [dict(row) for row in self.repo.list()]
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

    def add_fuel(self):
        dialog = FuelForm(self.db, self)
        if dialog.exec():
            self.repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def edit_fuel(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a transaction to edit.")
            return
        source_index = self.proxy.mapToSource(index)
        row = self.model._rows[source_index.row()]
        dialog = FuelForm(self.db, self, row)
        if dialog.exec():
            payload = dialog.payload()
            self.repo.update(row["id"], **payload)
            self.refresh()
            self.data_changed.emit()

    def delete_fuel(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a transaction to delete.")
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected transaction?")
        if confirm == QMessageBox.StandardButton.Yes:
            source_index = self.proxy.mapToSource(index)
            row = self.model._rows[source_index.row()]
            self.repo.delete(row["id"])
            self.refresh()
            self.data_changed.emit()
