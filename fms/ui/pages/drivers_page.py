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

from fms.repos.driver_repo import DriverRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.driver_form import DriverForm
from fms.ui.icon_loader import load_icon


class DriversPage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = DriverRepo(db)

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.add_btn = QPushButton("Add Driver")
        self.edit_btn = QPushButton("Edit Driver")
        toolbar.addWidget(self.add_btn)
        toolbar.addWidget(self.edit_btn)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Name", "full_name"),
                ("Phone", "phone"),
                ("License", "license_number"),
                ("Expiry", "license_expiry_date"),
                ("Truck Number", "vehicle_plate"),
                ("Active", "is_active"),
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

        self.add_btn.clicked.connect(self.add_driver)
        self.edit_btn.clicked.connect(self.edit_driver)

        self.refresh()

    def refresh(self):
        rows = [dict(row) for row in self.repo.list()]
        for row in rows:
            row["is_active"] = "Yes" if row.get("is_active") else "No"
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

    def add_driver(self):
        dialog = DriverForm(self.db, self)
        if dialog.exec():
            self.repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def edit_driver(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a driver to edit.")
            return
        source_index = self.proxy.mapToSource(index)
        row = self.model._rows[source_index.row()]
        dialog = DriverForm(self.db, self, row)
        if dialog.exec():
            self.repo.update(row["id"], **dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def update_icons(self, theme: str):
        self.add_btn.setIcon(load_icon("add", theme))
        self.edit_btn.setIcon(load_icon("edit", theme))
