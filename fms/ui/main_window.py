from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QStackedWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QToolButton,
    QFrame,
    QListWidgetItem,
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal

from fms.ui.icon_loader import load_icon

from fms.ui.pages.dashboard_page import DashboardPage
from fms.ui.pages.vehicles_page import VehiclesPage
from fms.ui.pages.tyres_page import TyresPage
from fms.ui.pages.fuel_page import FuelPage
from fms.ui.pages.fuel_theft_page import FuelTheftPage
from fms.ui.pages.maintenance_page import MaintenancePage
from fms.ui.pages.compliance_page import CompliancePage
from fms.ui.pages.drivers_page import DriversPage
from fms.ui.pages.expenditure_page import ExpenditurePage
from fms.ui.pages.map_page import MapPage
from fms.ui.pages.truck_movement_page import TruckMovementPage
from fms.ui.pages.truck_expenditure_summary_page import TruckExpenditureSummaryPage
from fms.ui.dialogs.logout_dialog import LogoutDialog
from fms.ui.dialogs.search_results_dialog import SearchResultsDialog


class MainWindow(QMainWindow):
    logout_requested = pyqtSignal()

    def __init__(self, db, current_user=None):
        super().__init__()
        self.db = db
        self.current_user = current_user or {}
        self.setWindowTitle("WILLBERG TRANSPORT APP")
        self.resize(1200, 720)

        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(14)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        side_layout = QVBoxLayout(self.sidebar)
        side_layout.setContentsMargins(16, 18, 16, 18)
        side_layout.setSpacing(12)
        brand = QLabel("WILLBERG TRANS APP")
        brand.setObjectName("brand")
        side_layout.addWidget(brand)

        menu_label = QLabel("MAIN MENU")
        menu_label.setObjectName("sectionLabel")
        side_layout.addWidget(menu_label)

        self.nav = QListWidget()
        self.nav_items = [
            ("Dashboard", "dashboard"),
            ("Vehicles", "vehicle"),
            ("Tyres", "tyre"),
            ("Fuel", "fuel"),
            ("Fuel Theft", "info"),
            ("Expenditure", "list"),
            ("Truck Expenditure Summary", "list"),
            ("Maintenance", "maintenance"),
            ("Compliance", "compliance"),
            ("Drivers", "user"),
            ("Truck Movement Sheet", "truck"),
            ("Map", "map_alt"),
        ]
        for label, _ in self.nav_items:
            self.nav.addItem(QListWidgetItem(label))
        self.nav.setObjectName("sidebarNav")
        self.nav.setIconSize(QSize(18, 18))
        side_layout.addWidget(self.nav, 1)

        side_layout.addStretch(1)

        main = QFrame()
        main.setObjectName("main")
        main_layout = QVBoxLayout(main)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        topbar = QFrame()
        topbar.setObjectName("topbar")
        top_layout = QHBoxLayout(topbar)
        top_layout.setContentsMargins(12, 10, 12, 10)
        top_layout.setSpacing(10)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search anything")
        self.search.setObjectName("search")
        top_layout.addWidget(self.search, 1)

        self.search_btn = QPushButton("Search")
        self.search_btn.setObjectName("primaryButton")
        top_layout.addWidget(self.search_btn)

        self.logout_btn = QPushButton("Log Out")
        self.logout_btn.setObjectName("ghostButton")
        top_layout.addWidget(self.logout_btn)

        avatar_text = self.current_user.get("full_name") or "Admin"
        avatar = QLabel(avatar_text[:3].upper())
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setFixedSize(32, 32)
        avatar.setObjectName("avatar")
        top_layout.addWidget(avatar)

        main_layout.addWidget(topbar)

        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages, 1)

        self.dashboard_page = DashboardPage(self.db)
        self.vehicles_page = VehiclesPage(self.db)
        self.tyres_page = TyresPage(self.db)
        self.fuel_page = FuelPage(self.db)
        self.fuel_theft_page = FuelTheftPage(self.db)
        self.expenditure_page = ExpenditurePage(self.db)
        self.truck_expenditure_summary_page = TruckExpenditureSummaryPage(self.db)
        self.maintenance_page = MaintenancePage(self.db)
        self.compliance_page = CompliancePage(self.db)
        self.drivers_page = DriversPage(self.db)
        self.truck_movement_page = TruckMovementPage(self.db)
        self.map_page = MapPage()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.vehicles_page)
        self.pages.addWidget(self.tyres_page)
        self.pages.addWidget(self.fuel_page)
        self.pages.addWidget(self.fuel_theft_page)
        self.pages.addWidget(self.expenditure_page)
        self.pages.addWidget(self.truck_expenditure_summary_page)
        self.pages.addWidget(self.maintenance_page)
        self.pages.addWidget(self.compliance_page)
        self.pages.addWidget(self.drivers_page)
        self.pages.addWidget(self.truck_movement_page)
        self.pages.addWidget(self.map_page)

        layout.addWidget(self.sidebar)
        layout.addWidget(main, 1)

        self.setCentralWidget(container)

        self.nav.currentRowChanged.connect(self._on_nav_changed)
        self.nav.setCurrentRow(0)

        self.vehicles_page.data_changed.connect(self.dashboard_page.refresh)
        self.tyres_page.data_changed.connect(self.dashboard_page.refresh)
        self.fuel_page.data_changed.connect(self.dashboard_page.refresh)
        self.fuel_theft_page.data_changed.connect(self.dashboard_page.refresh)
        self.expenditure_page.data_changed.connect(self.dashboard_page.refresh)
        self.expenditure_page.data_changed.connect(self.truck_expenditure_summary_page.refresh)
        self.truck_expenditure_summary_page.data_changed.connect(self.dashboard_page.refresh)
        self.maintenance_page.data_changed.connect(self.dashboard_page.refresh)
        self.compliance_page.data_changed.connect(self.dashboard_page.refresh)
        self.drivers_page.data_changed.connect(self.dashboard_page.refresh)

        self._theme = "dark"
        self.search_btn.clicked.connect(self._show_search_results)
        self.logout_btn.clicked.connect(self._on_logout)
        self._apply_styles()
        self._apply_icons()

    def _apply_styles(self):
        self.setStyleSheet(
            """
                * { font-family: "Roboto"; }
                QMainWindow { background: #6a6578; }
                #sidebar {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #5f52a3, stop:1 #2a2142);
                    border-radius: 16px;
                    color: #ffffff;
                }
                #brand {
                    color: #f6f5ff;
                    font-size: 20px;
                    font-weight: 800;
                    letter-spacing: 0.6px;
                    margin-bottom: 10px;
                }
                #sidebar QLabel { color: #e9e6ff; }
                #sectionLabel {
                    color: #b9b3d6;
                    font-size: 10px;
                    letter-spacing: 1px;
                    margin-top: 8px;
                }
                #logout { color: #c7c7d2; }
                #sidebarNav {
                    background: transparent;
                    color: #e6e1ff;
                    border: none;
                    padding: 0px;
                }
                #sidebarNav QScrollBar:vertical {
                    width: 0px;
                    background: transparent;
                }
                #sidebarNav QScrollBar:horizontal {
                    height: 0px;
                    background: transparent;
                }
                #sidebarNav::item {
                    padding: 12px 14px;
                    border-radius: 10px;
                    margin: 0px;
                }
                #sidebarNav::item:selected {
                    background: #3b2f64;
                    color: #ffffff;
                }
                #main { background: #2d2a38; border-radius: 18px; }
                #topbar {
                    background: #332f41;
                    border-radius: 12px;
                }
                #search {
                    background: #3a3647;
                    border: 1px solid #4a475a;
                    padding: 8px 12px;
                    border-radius: 10px;
                    color: #f1f1f6;
                }
                #primaryButton {
                    background: #6c5ce7;
                    color: #ffffff;
                    font-weight: 600;
                    border: none;
                    border-radius: 10px;
                    padding: 8px 14px;
                }
                #ghostButton {
                    background: transparent;
                    color: #e2def5;
                    border: 1px solid #4a475a;
                    border-radius: 10px;
                    padding: 8px 12px;
                }
                #iconButton {
                    background: #3a3647;
                    border: none;
                    border-radius: 10px;
                    padding: 6px 10px;
                    color: #e6e9f2;
                }
                #avatar {
                    background: #433f55;
                    border-radius: 16px;
                    color: #f1f1f6;
                    font-weight: 600;
                }
                QTableView, QTreeView {
                    background: #2f2b3b;
                    border: 1px solid #3f3a4f;
                    border-radius: 12px;
                    gridline-color: #3a3548;
                    alternate-background-color: #322e3f;
                    selection-background-color: #3e3660;
                    selection-color: #ffffff;
                }
                QHeaderView::section {
                    background: #2a2736;
                    border: none;
                    padding: 8px 10px;
                    color: #d9d6e8;
                    font-weight: 600;
                }
                QTableView::item, QTreeView::item {
                    padding: 8px 10px;
                    border-bottom: 1px solid #3a3548;
                    color: #ffffff;
                }
                QTableView::item:alternate, QTreeView::item:alternate {
                    background: #2c2937;
                }
                QTableView::item:selected, QTreeView::item:selected {
                    background: #3e3660;
                    color: #ffffff;
                }
                QHeaderView::section:first {
                    border-top-left-radius: 10px;
                }
                QHeaderView::section:last {
                    border-top-right-radius: 10px;
                }
                QScrollBar:vertical {
                    background: #f1f3f9;
                    width: 10px;
                    margin: 4px;
                    border-radius: 6px;
                }
                QScrollBar::handle:vertical {
                    background: #cdd5e6;
                    min-height: 20px;
                    border-radius: 6px;
                }
                QScrollBar::handle:vertical:hover { background: #b9c3db; }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                    height: 0px;
                }
                QScrollBar:horizontal {
                    background: #f1f3f9;
                    height: 10px;
                    margin: 4px;
                    border-radius: 6px;
                }
                QScrollBar::handle:horizontal {
                    background: #cdd5e6;
                    min-width: 20px;
                    border-radius: 6px;
                }
                QScrollBar::handle:horizontal:hover { background: #b9c3db; }
                QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                    width: 0px;
                }
                QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
                    background: #3a3647;
                    border: 1px solid #4a475a;
                    border-radius: 10px;
                    padding: 8px 10px;
                    color: #f1f1f6;
                }
                QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                    border: 1px solid #7f6bff;
                    background: #3a3647;
                }
                QComboBox::drop-down {
                    border: none;
                    width: 28px;
                }
                QComboBox::down-arrow {
                    image: none;
                    width: 0;
                    height: 0;
                    border-left: 5px solid transparent;
                    border-right: 5px solid transparent;
                    border-top: 6px solid #b6b3c4;
                    margin-right: 8px;
                }
                QComboBox QAbstractItemView {
                    background: #2f2b3b;
                    border: 1px solid #4a475a;
                    border-radius: 10px;
                    selection-background-color: #3e3660;
                    selection-color: #ffffff;
                    color: #ffffff;
                    outline: 0;
                    padding: 6px;
                }
                QComboBox QAbstractItemView::item {
                    color: #ffffff;
                }
            QDialog {
                background: #2a2736;
            }
            QDialog QLabel {
                color: #ffffff;
            }
            QCheckBox {
                color: #ffffff;
            }
            QMessageBox {
                background: #2a2736;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background: #3a3647;
                border: 1px solid #4a475a;
                border-radius: 8px;
                padding: 6px 10px;
                    color: #e6e1ff;
                }
                QPushButton:hover { border-color: #6c5ce7; }
                #panel {
                    background: #2f2b3b;
                    border-radius: 12px;
                    border: 1px solid #3f3a4f;
                }
                #pageTitle {
                    font-size: 16px;
                    font-weight: 600;
                    color: #ffffff;
                }
            """
        )

    def _apply_icons(self):
        theme = self._theme
        self.logout_btn.setIcon(load_icon("delete", theme))
        self.search_btn.setIcon(load_icon("search", theme))

        for idx, (_, icon_name) in enumerate(self.nav_items):
            item = self.nav.item(idx)
            if item:
                item.setIcon(load_icon(icon_name, "dark"))

        for page in [
            self.dashboard_page,
            self.vehicles_page,
            self.tyres_page,
            self.fuel_page,
            self.fuel_theft_page,
            self.expenditure_page,
            self.truck_expenditure_summary_page,
            self.maintenance_page,
            self.compliance_page,
            self.drivers_page,
            self.truck_movement_page,
            self.map_page,
        ]:
            if hasattr(page, "update_icons"):
                page.update_icons(theme)

    def _on_nav_changed(self, index: int):
        self.pages.setCurrentIndex(index)
        # No per-page filtering here; search uses results dialog.
        current = self.pages.currentWidget()
        if hasattr(current, "refresh"):
            current.refresh()

    def _show_search_results(self):
        query = self.search.text().strip()
        if not query:
            return
        results = self._collect_search_results(query)
        dialog = SearchResultsDialog(query, results, self)
        dialog.result_selected.connect(self._jump_to_result)
        dialog.exec()

    def _collect_search_results(self, query: str) -> list[dict]:
        query_lower = query.lower()
        results: list[dict] = []

        def scan_rows(section: str, rows: list[dict], fields: list[str], target: str = ""):
            for idx, row in enumerate(rows):
                values = [str(row.get(field, "")) for field in fields]
                hay = " ".join(values).lower()
                if query_lower in hay:
                    results.append(
                        {
                            "section": section,
                            "match": row.get(fields[0], ""),
                            "details": " | ".join(values),
                            "row_index": idx,
                            "target": target,
                        }
                    )

        if hasattr(self.dashboard_page, "notifications_model"):
            scan_rows(
                "Notifications",
                self.dashboard_page.notifications_model._rows,
                ["title", "severity", "status", "created_at"],
                "notifications",
            )
        if hasattr(self.vehicles_page, "model"):
            scan_rows(
                "Vehicles",
                self.vehicles_page.model._rows,
                ["plate_number", "make", "model", "status"],
            )
        if hasattr(self.tyres_page, "model"):
            scan_rows(
                "Tyres",
                self.tyres_page.model._rows,
                ["tyre_code", "brand", "status", "current_vehicle"],
            )
        if hasattr(self.fuel_page, "model"):
            scan_rows(
                "Fuel",
                self.fuel_page.model._rows,
                ["transaction_datetime", "plate_number", "vendor", "amount"],
            )
        if hasattr(self.fuel_theft_page, "model"):
            scan_rows(
                "Fuel Theft",
                self.fuel_theft_page.model._rows,
                ["incident_date", "vehicle_plate", "driver_name", "amount"],
            )
        if hasattr(self.maintenance_page, "service_model"):
            scan_rows(
                "Service Plans",
                self.maintenance_page.service_model._rows,
                ["plate_number", "plan_name", "next_due_date", "next_due_odometer_km"],
                "service",
            )
        if hasattr(self.maintenance_page, "work_model"):
            scan_rows(
                "Work Orders",
                self.maintenance_page.work_model._rows,
                ["plate_number", "status", "category", "description"],
                "work",
            )
        if hasattr(self.compliance_page, "model"):
            scan_rows(
                "Compliance",
                self.compliance_page.model._rows,
                ["owner_display", "doc_type", "reference_number", "status"],
            )
        if hasattr(self.drivers_page, "model"):
            scan_rows(
                "Drivers",
                self.drivers_page.model._rows,
                ["full_name", "license_number", "vehicle_plate", "is_active"],
            )
        if hasattr(self.truck_movement_page, "model"):
            scan_rows(
                "Truck Movements",
                self.truck_movement_page.model._rows,
                ["movement_date", "vehicle_plate", "driver_name", "origin", "destination"],
                "truck",
            )

        return results

    def _jump_to_result(self, result: dict):
        section = result.get("section")
        row_index = result.get("row_index")
        target = result.get("target")

        if section == "Notifications":
            self.pages.setCurrentWidget(self.dashboard_page)
            if hasattr(self.dashboard_page, "select_notification_row"):
                self.dashboard_page.select_notification_row(row_index)
            return
        if section == "Vehicles":
            self.pages.setCurrentWidget(self.vehicles_page)
            if hasattr(self.vehicles_page, "select_row"):
                self.vehicles_page.select_row(row_index)
            return
        if section == "Tyres":
            self.pages.setCurrentWidget(self.tyres_page)
            if hasattr(self.tyres_page, "select_row"):
                self.tyres_page.select_row(row_index)
            return
        if section == "Fuel":
            self.pages.setCurrentWidget(self.fuel_page)
            if hasattr(self.fuel_page, "select_row"):
                self.fuel_page.select_row(row_index)
            return
        if section == "Fuel Theft":
            self.pages.setCurrentWidget(self.fuel_theft_page)
            if hasattr(self.fuel_theft_page, "select_row"):
                self.fuel_theft_page.select_row(row_index)
            return
        if section == "Service Plans":
            self.pages.setCurrentWidget(self.maintenance_page)
            if hasattr(self.maintenance_page, "select_service_row"):
                self.maintenance_page.select_service_row(row_index)
            return
        if section == "Work Orders":
            self.pages.setCurrentWidget(self.maintenance_page)
            if hasattr(self.maintenance_page, "select_work_row"):
                self.maintenance_page.select_work_row(row_index)
            return
        if section == "Compliance":
            self.pages.setCurrentWidget(self.compliance_page)
            if hasattr(self.compliance_page, "select_row"):
                self.compliance_page.select_row(row_index)
            return
        if section == "Drivers":
            self.pages.setCurrentWidget(self.drivers_page)
            if hasattr(self.drivers_page, "select_row"):
                self.drivers_page.select_row(row_index)
            return
        if section == "Truck Movements":
            self.pages.setCurrentWidget(self.truck_movement_page)
            if hasattr(self.truck_movement_page, "select_row"):
                self.truck_movement_page.select_row(row_index)
            return


    def _on_logout(self):
        dialog = LogoutDialog(self)
        if dialog.exec():
            self.logout_requested.emit()
