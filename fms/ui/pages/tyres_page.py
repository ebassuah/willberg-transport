from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTreeView,
    QMessageBox,
    QDialog,
    QFormLayout,
    QComboBox,
    QDoubleSpinBox,
    QDialogButtonBox,
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtCore import QSortFilterProxyModel, QRegularExpression

from fms.repos.tyre_repo import TyreRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.tyre_form import TyreForm
from fms.ui.dialogs.tyre_fitment_form import TyreFitmentForm
from fms.ui.dialogs.tyre_inspection_form import TyreInspectionForm
from fms.ui.dialogs.tyre_detail_dialog import TyreDetailDialog
from fms.ui.icon_loader import load_icon


class TyreRemoveForm(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Remove Tyre")

        layout = QFormLayout(self)

        self.reason = QComboBox()
        self.reason.addItems(["wear", "puncture", "swap", "retread", "scrap"])
        self.odometer = QDoubleSpinBox()
        self.odometer.setRange(0, 1_000_000)
        self.odometer.setDecimals(1)

        layout.addRow("Reason", self.reason)
        layout.addRow("Odometer (km)", self.odometer)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def payload(self):
        return {
            "removal_reason": self.reason.currentText(),
            "removed_odometer_km": self.odometer.value(),
        }


class TyresPage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = TyreRepo(db)

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.add_btn = QPushButton("Add Tyre")
        self.edit_btn = QPushButton("Edit Tyre")
        self.fit_btn = QPushButton("Fit Tyre")
        self.remove_btn = QPushButton("Remove Tyre")
        self.inspect_btn = QPushButton("Add Inspection")
        self.details_btn = QPushButton("View Details")
        self.delete_btn = QPushButton("Delete Tyre")
        toolbar.addWidget(self.add_btn)
        toolbar.addWidget(self.edit_btn)
        toolbar.addWidget(self.fit_btn)
        toolbar.addWidget(self.remove_btn)
        toolbar.addWidget(self.inspect_btn)
        toolbar.addWidget(self.details_btn)
        toolbar.addWidget(self.delete_btn)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Tyre Code", "tyre_code"),
                ("Brand", "brand"),
                ("Size", "size"),
                ("Status", "status"),
                ("Vehicle", "current_vehicle"),
                ("Position", "current_position"),
                ("Expected Life", "expected_life_km"),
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

        self.add_btn.clicked.connect(self.add_tyre)
        self.edit_btn.clicked.connect(self.edit_tyre)
        self.fit_btn.clicked.connect(self.fit_tyre)
        self.remove_btn.clicked.connect(self.remove_tyre)
        self.inspect_btn.clicked.connect(self.add_inspection)
        self.details_btn.clicked.connect(self.view_details)
        self.delete_btn.clicked.connect(self.delete_tyre)

        self.refresh()

    def update_icons(self, theme: str):
        self.add_btn.setIcon(load_icon("add", theme))
        self.edit_btn.setIcon(load_icon("edit", theme))
        self.fit_btn.setIcon(load_icon("check", theme))
        self.remove_btn.setIcon(load_icon("delete", theme))
        self.inspect_btn.setIcon(load_icon("list", theme))
        self.details_btn.setIcon(load_icon("eye", theme))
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

    def _selected(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a tyre first.")
            return None
        source_index = self.proxy.mapToSource(index)
        return self.model._rows[source_index.row()]

    def add_tyre(self):
        dialog = TyreForm(self)
        if dialog.exec():
            self.repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def edit_tyre(self):
        row = self._selected()
        if not row:
            return
        dialog = TyreForm(self, row)
        if dialog.exec():
            self.repo.update(row["id"], **dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def fit_tyre(self):
        row = self._selected()
        if not row:
            return
        active = self.repo.get_active_fitment(row["id"])
        if active:
            QMessageBox.information(self, "Already fitted", "Tyre is already fitted to a vehicle.")
            return
        dialog = TyreFitmentForm(self.db, self)
        if dialog.exec():
            self.repo.fit(row["id"], **dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def remove_tyre(self):
        row = self._selected()
        if not row:
            return
        active = self.repo.get_active_fitment(row["id"])
        if not active:
            QMessageBox.information(self, "Not fitted", "Tyre is not currently fitted.")
            return
        dialog = TyreRemoveForm(self)
        if dialog.exec():
            payload = dialog.payload()
            self.repo.remove(active["id"], row["id"], **payload)
            self.refresh()
            self.data_changed.emit()

    def add_inspection(self):
        row = self._selected()
        if not row:
            return
        dialog = TyreInspectionForm(self.db, self)
        if dialog.exec():
            payload = dialog.payload()
            self.repo.add_inspection(row["id"], **payload)
            self.data_changed.emit()

    def view_details(self):
        row = self._selected()
        if not row:
            return
        fitments = [dict(r) for r in self.repo.list_fitments(row["id"])]
        inspections = [dict(r) for r in self.repo.list_inspections(row["id"])]
        dialog = TyreDetailDialog(row, fitments, inspections, self)
        dialog.exec()

    def delete_tyre(self):
        row = self._selected()
        if not row:
            return
        active = self.repo.get_active_fitment(row["id"])
        if active:
            QMessageBox.information(self, "In use", "Remove the tyre from a vehicle before deleting.")
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected tyre?")
        if confirm == QMessageBox.StandardButton.Yes:
            self.repo.delete(row["id"])
            self.refresh()
            self.data_changed.emit()
