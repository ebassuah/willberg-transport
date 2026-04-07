from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTreeView,
    QMessageBox,
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtCore import QSortFilterProxyModel

from fms.repos.fuel_theft_repo import FuelTheftRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.fuel_theft_form import FuelTheftForm
from fms.ui.icon_loader import load_icon


class FuelTheftPage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = FuelTheftRepo(db)

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.add_btn = QPushButton("Add Fuel Theft")
        self.edit_btn = QPushButton("Edit Record")
        self.delete_btn = QPushButton("Delete Record")
        self.run_checks_btn = QPushButton("Run Theft Checks")
        toolbar.addWidget(self.add_btn)
        toolbar.addWidget(self.edit_btn)
        toolbar.addWidget(self.delete_btn)
        toolbar.addWidget(self.run_checks_btn)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Date", "incident_date"),
                ("Fuel Date", "fuel_datetime"),
                ("Vehicle", "vehicle_plate"),
                ("Driver", "driver_name"),
                ("Liters", "liters"),
                ("Amount", "amount"),
                ("Distance (km)", "distance_km"),
                ("Expected (L)", "expected_liters"),
                ("Location", "location_text"),
                ("Reason", "notes"),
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

        self.add_btn.clicked.connect(self.add_record)
        self.edit_btn.clicked.connect(self.edit_record)
        self.delete_btn.clicked.connect(self.delete_record)
        self.run_checks_btn.clicked.connect(self.run_checks)

        self.refresh()

    def update_icons(self, theme: str):
        self.add_btn.setIcon(load_icon("add", theme))
        self.edit_btn.setIcon(load_icon("edit", theme))
        self.delete_btn.setIcon(load_icon("delete", theme))
        self.run_checks_btn.setIcon(load_icon("refresh", theme))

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

    def add_record(self):
        dialog = FuelTheftForm(self.db, self)
        if dialog.exec():
            payload = dialog.payload()
            self.repo.create(**payload)
            self.refresh()
            self.data_changed.emit()

    def edit_record(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a record to edit.")
            return
        source_index = self.proxy.mapToSource(index)
        row = self.model._rows[source_index.row()]
        dialog = FuelTheftForm(self.db, self, row)
        if dialog.exec():
            payload = dialog.payload()
            self.repo.update(
                row["id"],
                payload["incident_date"],
                payload["vehicle_id"],
                payload["driver_id"],
                payload["liters"],
                payload["amount"],
                payload["distance_km"],
                payload["expected_liters"],
                payload["location_text"],
                payload["notes"],
            )
            self.refresh()
            self.data_changed.emit()

    def delete_record(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a record to delete.")
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected record?")
        if confirm == QMessageBox.StandardButton.Yes:
            source_index = self.proxy.mapToSource(index)
            row = self.model._rows[source_index.row()]
            self.repo.delete(row["id"])
            self.refresh()
            self.data_changed.emit()

    def run_checks(self):
        inserted = self.repo.detect_from_fuel_transactions()
        QMessageBox.information(
            self,
            "Fuel Theft Checks",
            f"Checks completed. {inserted} potential theft(s) flagged.",
        )
        self.refresh()
        self.data_changed.emit()
