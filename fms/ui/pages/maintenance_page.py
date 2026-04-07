from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTreeView,
    QLabel,
    QMessageBox,
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtCore import QSortFilterProxyModel, QRegularExpression

from fms.repos.service_plan_repo import ServicePlanRepo
from fms.repos.work_order_repo import WorkOrderRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.service_plan_form import ServicePlanForm
from fms.ui.dialogs.work_order_form import WorkOrderForm
from fms.ui.icon_loader import load_icon


class MaintenancePage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.service_repo = ServicePlanRepo(db)
        self.work_repo = WorkOrderRepo(db)

        layout = QVBoxLayout(self)

        service_title = QLabel("Service Plans")
        service_title.setStyleSheet("color: #ffffff; font-weight: 700;")
        layout.addWidget(service_title)
        service_toolbar = QHBoxLayout()
        self.add_plan_btn = QPushButton("Add Service Plan")
        self.edit_plan_btn = QPushButton("Edit Service Plan")
        self.delete_plan_btn = QPushButton("Delete Plan")
        service_toolbar.addWidget(self.add_plan_btn)
        service_toolbar.addWidget(self.edit_plan_btn)
        service_toolbar.addWidget(self.delete_plan_btn)
        service_toolbar.addStretch()
        layout.addLayout(service_toolbar)

        self.service_table = QTreeView()
        self.service_model = SimpleTableModel(
            [
                ("Vehicle", "plate_number"),
                ("Plan", "plan_name"),
                ("Interval KM", "interval_km"),
                ("Interval Days", "interval_days"),
                ("Next Due Date", "next_due_date"),
                ("Next Due KM", "next_due_odometer_km"),
            ],
            [],
        )
        self.service_proxy = QSortFilterProxyModel(self)
        self.service_proxy.setSourceModel(self.service_model)
        self.service_proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.service_proxy.setFilterKeyColumn(-1)
        self.service_table.setModel(self.service_proxy)
        self.service_table.header().setStretchLastSection(True)
        self.service_table.setAlternatingRowColors(True)
        layout.addWidget(self.service_table)

        work_title = QLabel("Work Orders")
        work_title.setStyleSheet("color: #ffffff; font-weight: 700;")
        layout.addWidget(work_title)
        work_toolbar = QHBoxLayout()
        self.add_work_btn = QPushButton("Add Work Order")
        self.close_work_btn = QPushButton("Close Work Order")
        self.delete_work_btn = QPushButton("Delete Work Order")
        work_toolbar.addWidget(self.add_work_btn)
        work_toolbar.addWidget(self.close_work_btn)
        work_toolbar.addWidget(self.delete_work_btn)
        work_toolbar.addStretch()
        layout.addLayout(work_toolbar)

        self.work_table = QTreeView()
        self.work_model = SimpleTableModel(
            [
                ("Opened", "opened_at"),
                ("Vehicle", "plate_number"),
                ("Status", "status"),
                ("Category", "category"),
                ("Odometer", "odometer_km"),
                ("Description", "description"),
            ],
            [],
        )
        self.work_proxy = QSortFilterProxyModel(self)
        self.work_proxy.setSourceModel(self.work_model)
        self.work_proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.work_proxy.setFilterKeyColumn(-1)
        self.work_table.setModel(self.work_proxy)
        self.work_table.header().setStretchLastSection(True)
        self.work_table.setAlternatingRowColors(True)
        layout.addWidget(self.work_table)

        self.add_plan_btn.clicked.connect(self.add_plan)
        self.edit_plan_btn.clicked.connect(self.edit_plan)
        self.delete_plan_btn.clicked.connect(self.delete_plan)
        self.add_work_btn.clicked.connect(self.add_work_order)
        self.close_work_btn.clicked.connect(self.close_work_order)
        self.delete_work_btn.clicked.connect(self.delete_work_order)

        self.refresh()

    def update_icons(self, theme: str):
        self.add_plan_btn.setIcon(load_icon("add", theme))
        self.edit_plan_btn.setIcon(load_icon("edit", theme))
        self.delete_plan_btn.setIcon(load_icon("delete", theme))
        self.add_work_btn.setIcon(load_icon("add", theme))
        self.close_work_btn.setIcon(load_icon("check", theme))
        self.delete_work_btn.setIcon(load_icon("delete", theme))

    def refresh(self):
        plans = [dict(row) for row in self.service_repo.list()]
        self.service_model.set_rows(plans)
        work_orders = [dict(row) for row in self.work_repo.list()]
        self.work_model.set_rows(work_orders)

    def apply_filter(self, text: str):
        self.service_proxy.setFilterFixedString(text)
        self.work_proxy.setFilterFixedString(text)

    def select_service_row(self, row_index: int):
        if row_index is None:
            return
        source_index = self.service_model.index(row_index, 0)
        proxy_index = self.service_proxy.mapFromSource(source_index)
        if proxy_index.isValid():
            self.service_table.setCurrentIndex(proxy_index)
            self.service_table.scrollTo(proxy_index)

    def select_work_row(self, row_index: int):
        if row_index is None:
            return
        source_index = self.work_model.index(row_index, 0)
        proxy_index = self.work_proxy.mapFromSource(source_index)
        if proxy_index.isValid():
            self.work_table.setCurrentIndex(proxy_index)
            self.work_table.scrollTo(proxy_index)

    def add_plan(self):
        dialog = ServicePlanForm(self.db, self)
        if dialog.exec():
            self.service_repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def edit_plan(self):
        index = self.service_table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a service plan to edit.")
            return
        source_index = self.service_proxy.mapToSource(index)
        row = self.service_model._rows[source_index.row()]
        dialog = ServicePlanForm(self.db, self, row)
        if dialog.exec():
            payload = dialog.payload()
            self.service_repo.update(row["id"], **payload)
            self.refresh()
            self.data_changed.emit()

    def delete_plan(self):
        index = self.service_table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a service plan to delete.")
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected service plan?")
        if confirm == QMessageBox.StandardButton.Yes:
            source_index = self.service_proxy.mapToSource(index)
            row = self.service_model._rows[source_index.row()]
            self.service_repo.delete(row["id"])
            self.refresh()
            self.data_changed.emit()

    def add_work_order(self):
        dialog = WorkOrderForm(self.db, self)
        if dialog.exec():
            self.work_repo.create(**dialog.payload())
            self.refresh()
            self.data_changed.emit()

    def close_work_order(self):
        index = self.work_table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a work order to close.")
            return
        source_index = self.work_proxy.mapToSource(index)
        row = self.work_model._rows[source_index.row()]
        self.work_repo.close(row["id"])
        self.refresh()
        self.data_changed.emit()

    def delete_work_order(self):
        index = self.work_table.currentIndex()
        if not index.isValid():
            QMessageBox.information(self, "Select", "Select a work order to delete.")
            return
        confirm = QMessageBox.question(self, "Delete", "Delete selected work order?")
        if confirm == QMessageBox.StandardButton.Yes:
            source_index = self.work_proxy.mapToSource(index)
            row = self.work_model._rows[source_index.row()]
            self.work_repo.delete(row["id"])
            self.refresh()
            self.data_changed.emit()
