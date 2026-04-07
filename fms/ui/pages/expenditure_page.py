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

from fms.repos.expenditure_repo import ExpenditureRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.expenditure_form import ExpenditureForm
from fms.ui.icon_loader import load_icon


class ExpenditurePage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = ExpenditureRepo(db)

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.add_btn = QPushButton("Add Expense")
        self.edit_btn = QPushButton("Edit Expense")
        self.delete_btn = QPushButton("Delete Expense")
        toolbar.addWidget(self.add_btn)
        toolbar.addWidget(self.edit_btn)
        toolbar.addWidget(self.delete_btn)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Date", "expense_date"),
                ("Amount", "amount"),
                ("Vendor", "vendor"),
                ("Vehicle", "vehicle_plate"),
                ("Category", "category"),
                ("Fault Type", "fault_type"),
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

        self.add_btn.clicked.connect(self.add_expense)
        self.edit_btn.clicked.connect(self.edit_expense)
        self.delete_btn.clicked.connect(self.delete_expense)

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

    def add_expense(self):
        dialog = ExpenditureForm(self.db, self)
        if dialog.exec():
            self.repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def edit_expense(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select an expense to edit.")
            return
        source_index = self.proxy.mapToSource(index)
        row = self.model._rows[source_index.row()]
        dialog = ExpenditureForm(self.db, self, row)
        if dialog.exec():
            self.repo.update(row["id"], **dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def delete_expense(self):
        index = self.table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select an expense to delete.")
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected expense?")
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
