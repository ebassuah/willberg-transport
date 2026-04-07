from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QGridLayout,
    QFrame,
    QTreeView,
    QPushButton,
    QHBoxLayout,
    QGraphicsDropShadowEffect,
    QScrollArea,
    QSizePolicy,
    QSplitter,
)
from PyQt6.QtCore import Qt, QMimeData, QSize, QDateTime
from PyQt6.QtCore import QSortFilterProxyModel, QRegularExpression
from PyQt6.QtGui import QColor, QDrag
import pyqtgraph as pg

from fms.services.dashboard_service import DashboardService
from fms.repos.notification_repo import NotificationRepo
from fms.services.notifications_service import NotificationsService
from fms.ui.table_model import SimpleTableModel
from fms.ui.widgets.pie_chart import PieChart
from fms.ui.icon_loader import load_icon


class KpiCard(QFrame):
    def __init__(self, title: str, key: str, parent=None):
        super().__init__(parent)
        self.key = key
        self.setObjectName("kpiCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setMinimumSize(QSize(180, 90))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setObjectName("kpiTitle")
        value_label = QLabel("0")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("font-size: 30px; font-weight: bold; color: #ffffff;")
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        self.value_label = value_label

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            drag = QDrag(self)
            mime = QMimeData()
            mime.setText(self.key)
            drag.setMimeData(mime)
            drag.exec()


class KpiGridWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.layout = QGridLayout(self)
        self.layout.setSpacing(12)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self._order: list[str] = []
        self._cards: dict[str, KpiCard] = {}

    def add_card(self, card: KpiCard):
        self._cards[card.key] = card
        self._order.append(card.key)
        self._rebuild()

    def _rebuild(self):
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().setParent(None)

        columns = 3
        for idx, key in enumerate(self._order):
            row = idx // columns
            col = idx % columns
            self.layout.addWidget(self._cards[key], row, col)
        for col in range(columns):
            self.layout.setColumnStretch(col, 1)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event):
        source_key = event.mimeData().text()
        target = self.childAt(event.position().toPoint())
        while target and not isinstance(target, KpiCard):
            target = target.parentWidget()
        if not target or source_key not in self._order:
            return
        target_key = target.key
        if source_key != target_key:
            src_idx = self._order.index(source_key)
            tgt_idx = self._order.index(target_key)
            self._order[src_idx], self._order[tgt_idx] = self._order[tgt_idx], self._order[src_idx]
            self._rebuild()
        event.acceptProposedAction()


class DashboardPage(QWidget):
    MONEY_KEYS = {"fuel_mtd", "expenditure_mtd", "expenditure_per_vehicle"}
    CURRENCY_SYMBOL = "₵"

    def __init__(self, db):
        super().__init__()
        self.setStyleSheet(
            """
            #kpiCard, #panel {
                background: #2f2b3b;
                border-radius: 20px;
                border: 1px solid #3f3a4f;
            }
            #sectionTitle {
                font-size: 14px;
                font-weight: 600;
                color: #ffffff;
            }
            QLabel#recentNotificationsTitle {
                color: #ffffff;
            }
            #kpiTitle {
                color: #ffffff;
                font-size: 15px;
                letter-spacing: 0.5px;
            }
            QTreeView {
                color: #ffffff;
                background: #2f2b3b;
                border: 1px solid #3f3a4f;
            }
            QTreeView::item {
                color: #ffffff;
            }
            QTreeView::item:selected {
                background: #3e3660;
                color: #ffffff;
            }
            QSplitter::handle {
                background: #3a3548;
            }
            QSplitter::handle:vertical {
                height: 8px;
                border-radius: 4px;
            }
            QSplitter::handle:horizontal {
                width: 8px;
                border-radius: 4px;
            }
            """
        )
        self.db = db
        self.dashboard_service = DashboardService(db)
        self.notification_repo = NotificationRepo(db)
        self.notifications_service = NotificationsService(db)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        root.addWidget(scroll)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(12)
        scroll.setWidget(container)

        self.kpi_grid = KpiGridWidget()
        layout.addWidget(self.kpi_grid)

        self.kpi_cards = {}
        for idx, key in enumerate([
            ("Fleet Size", "vehicles"),
            ("Active Vehicles", "active"),
            ("Fuel Spend", "fuel_mtd"),
            ("Expenditure MTD", "expenditure_mtd"),
            ("Expenditure / Vehicle (0 vehicles)", "expenditure_per_vehicle"),
            ("Overdue Services", "overdue_services"),
            ("Expiring Docs (30d)", "expiring_docs"),
        ]):
            card = KpiCard(key[0], key[1])
            self._apply_shadow(card)
            self.kpi_cards[key[1]] = card
            self.kpi_grid.add_card(card)

        charts_split = QSplitter(Qt.Orientation.Horizontal)

        self.fuel_chart = pg.PlotWidget()
        self.fuel_chart.setTitle("Fuel Cost")
        self.fuel_chart.showGrid(x=True, y=True, alpha=0.3)
        self.fuel_chart.setBackground("w")
        self.fuel_bar = None

        self.work_pie = PieChart()
        pie_container = QWidget()
        pie_layout = QVBoxLayout(pie_container)
        pie_layout.setContentsMargins(0, 0, 0, 0)
        pie_title = QLabel("Work Orders Status")
        pie_title.setObjectName("sectionTitle")
        pie_layout.addWidget(pie_title)
        pie_layout.addWidget(self.work_pie)

        fuel_panel = self._wrap_panel(self.fuel_chart)
        work_panel = self._wrap_panel(pie_container)
        charts_split.addWidget(fuel_panel)
        charts_split.addWidget(work_panel)
        charts_split.setStretchFactor(0, 2)
        charts_split.setStretchFactor(1, 1)

        header = QHBoxLayout()
        header_label = QLabel("Recent Notification")
        header_label.setObjectName("recentNotificationsTitle")
        header_label.setStyleSheet("color: #ffffff; font-weight: 600;")
        header.addWidget(header_label)
        self.last_checked = QLabel("")
        self.last_checked.setObjectName("kpiTitle")
        header.addWidget(self.last_checked)
        header.addStretch()
        self.clear_notifications_btn = QPushButton("Clear")
        header.addWidget(self.clear_notifications_btn)
        self.run_checks_btn = QPushButton("Run Checks")
        header.addWidget(self.run_checks_btn)
        notifications_wrap = QWidget()
        notifications_layout = QVBoxLayout(notifications_wrap)
        notifications_layout.setContentsMargins(0, 0, 0, 0)
        notifications_layout.addLayout(header)
        self.notifications_table = QTreeView()
        self.notifications_model = SimpleTableModel(
            [
                ("Created", "created_at"),
                ("Severity", "severity"),
                ("Title", "title"),
                ("Status", "status"),
            ],
            [],
        )
        self.notifications_proxy = QSortFilterProxyModel(self)
        self.notifications_proxy.setSourceModel(self.notifications_model)
        self.notifications_proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.notifications_proxy.setFilterKeyColumn(-1)
        self.notifications_table.setModel(self.notifications_proxy)
        self.notifications_table.header().setStretchLastSection(True)
        self.notifications_table.setAlternatingRowColors(True)
        notifications_layout.addWidget(self._wrap_panel(self.notifications_table))

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(charts_split)
        splitter.addWidget(notifications_wrap)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)

        self.run_checks_btn.clicked.connect(self._run_checks_clicked)
        self.clear_notifications_btn.clicked.connect(self._clear_notifications)
        self.refresh()

    def _wrap_panel(self, widget: QWidget) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(12, 12, 12, 12)
        panel_layout.addWidget(widget)
        self._apply_shadow(panel)
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return panel

    def _apply_shadow(self, widget: QWidget):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(18)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 40))
        widget.setGraphicsEffect(shadow)

    def update_icons(self, theme: str):
        self.run_checks_btn.setIcon(load_icon("refresh", theme))

    def refresh(self):
        self.notifications_service.run_checks()
        kpis = self.dashboard_service.kpis()
        for key, value in kpis.items():
            card = self.kpi_cards.get(key)
            if card:
                if key in self.MONEY_KEYS:
                    try:
                        number = float(value)
                        card.value_label.setText(f"{self.CURRENCY_SYMBOL}{number:,.2f}")
                    except (TypeError, ValueError):
                        card.value_label.setText(str(value))
                else:
                    card.value_label.setText(str(value))

        vehicles_count = kpis.get("vehicles", 0)
        exp_card = self.kpi_cards.get("expenditure_per_vehicle")
        if exp_card:
            title_label = exp_card.findChild(QLabel, "kpiTitle")
            if title_label:
                title_label.setText(f"Expenditure / Vehicle ({vehicles_count} vehicles)")

        self._refresh_charts()

        notifications = [dict(row) for row in self.notification_repo.list_recent()]
        self.notifications_model.set_rows(notifications)

    def apply_filter(self, text: str):
        self.notifications_proxy.setFilterFixedString(text)

    def select_notification_row(self, row_index: int):
        if row_index is None:
            return
        source_index = self.notifications_model.index(row_index, 0)
        proxy_index = self.notifications_proxy.mapFromSource(source_index)
        if proxy_index.isValid():
            self.notifications_table.setCurrentIndex(proxy_index)
            self.notifications_table.scrollTo(proxy_index)

    def _run_checks_clicked(self):
        self.refresh()
        self.last_checked.setText(
            f"Last checked: {QDateTime.currentDateTime().toString('yyyy-MM-dd HH:mm')}"
        )

    def _clear_notifications(self):
        self.db.execute("DELETE FROM notifications")
        self.notifications_model.set_rows([])

    def _refresh_charts(self):
        fuel_points = self.dashboard_service.fuel_cost_trend(30)
        if fuel_points:
            x = list(range(len(fuel_points)))
            y = [point[1] for point in fuel_points]
            if self.fuel_bar:
                self.fuel_chart.removeItem(self.fuel_bar)
            self.fuel_bar = pg.BarGraphItem(x=x, height=y, width=0.6, brush=pg.mkBrush("#3b6ef5"))
            self.fuel_chart.addItem(self.fuel_bar)
            self.fuel_chart.getPlotItem().getAxis("bottom").setTicks(
                [[(idx, fuel_points[idx][0]) for idx in x if idx % 5 == 0]]
            )
        else:
            if self.fuel_bar:
                self.fuel_chart.removeItem(self.fuel_bar)
                self.fuel_bar = None

        status_counts = self.dashboard_service.work_order_status_counts()
        if status_counts:
            labels, values = zip(*status_counts)
            colors = ["#3b82f6", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6"]
            self.work_pie.set_data(list(zip(labels, values)), colors)
        else:
            self.work_pie.set_data([], ["#1a65d4"])
