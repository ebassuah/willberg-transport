from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
    QTreeView,
    QMessageBox,
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtCore import QSortFilterProxyModel, QRegularExpression

from fms.repos.truck_movement_repo import TruckMovementRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.truck_movement_form import TruckMovementForm
from fms.ui.icon_loader import load_icon


class TruckMovementPage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = TruckMovementRepo(db)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Truck Movement Sheet")
        title.setObjectName("pageTitle")
        header.addWidget(title)
        header.addStretch()
        self.add_btn = QPushButton("New Entry")
        self.edit_btn = QPushButton("Edit Entry")
        self.delete_btn = QPushButton("Delete Entry")
        header.addWidget(self.add_btn)
        header.addWidget(self.edit_btn)
        header.addWidget(self.delete_btn)
        layout.addLayout(header)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Date", "movement_date"),
                ("Vehicle", "vehicle_plate"),
                ("Driver", "driver_name"),
                ("Origin", "origin"),
                ("Destination", "destination"),
                ("Odometer", "odometer_km"),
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
        panel_layout.addWidget(self.table)
        layout.addWidget(panel)

        self.add_btn.clicked.connect(self.add_entry)
        self.edit_btn.clicked.connect(self.edit_entry)
        self.delete_btn.clicked.connect(self.delete_entry)

        self.refresh()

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

    def add_entry(self):
        dialog = TruckMovementForm(self.db, self)
        if dialog.exec():
            self.repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def edit_entry(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select an entry to edit.")
            return
        source_index = self.proxy.mapToSource(index)
        row = self.model._rows[source_index.row()]
        dialog = TruckMovementForm(self.db, self, row)
        if dialog.exec():
            self.repo.update(row["id"], **dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def delete_entry(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select an entry to delete.")
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected entry?")
        if confirm == QMessageBox.StandardButton.Yes:
            source_index = self.proxy.mapToSource(index)
            row = self.model._rows[source_index.row()]
            self.repo.delete(row["id"])
            self.refresh()
            self.data_changed.emit()

    def update_icons(self, theme: str):
        self.add_btn.setIcon(load_icon("add", theme))
        self.edit_btn.setIcon(load_icon("edit", theme))
        self.delete_btn.setIcon(load_icon("delete", theme))
