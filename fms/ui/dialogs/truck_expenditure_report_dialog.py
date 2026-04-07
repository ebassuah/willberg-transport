from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QTreeView,
    QFrame,
    QHBoxLayout,
    QGridLayout,
    QWidget,
    QPushButton,
)
from PyQt6.QtCore import QDateTime, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtPrintSupport import QPrintDialog, QPrinter
from PyQt6.QtGui import QPageSize

from fms.ui.table_model import SimpleTableModel


class TruckExpenditureReportDialog(QDialog):
    def __init__(self, rows: list[dict], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Truck Expenditure Report")
        self.setMinimumSize(820, 540)

        total_expenditure = sum((row.get("total_amount", 0) or 0) for row in rows)
        truck_count = len(rows)
        highest_row = max(rows, key=lambda r: r.get("total_amount", 0) or 0, default=None)
        highest_truck = highest_row.get("vehicle_plate") if highest_row else "N/A"
        highest_amount = highest_row.get("total_amount") if highest_row else 0

        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(18, 18, 18, 18)

        self.setStyleSheet(
            """
            QDialog {
                background: #e7eef9;
            }
            QFrame#header {
                background: #2f64c5;
                border-radius: 12px;
            }
            QLabel#headerTitle {
                color: #ffffff;
                font-size: 18px;
                font-weight: 700;
            }
            QLabel#headerSub {
                color: #d9e5ff;
                font-size: 11px;
            }
            QLabel#pill {
                background: rgba(255, 255, 255, 0.2);
                color: #ffffff;
                border-radius: 10px;
                padding: 4px 10px;
                font-size: 10px;
            }
            QFrame#card {
                background: #ffffff;
                border: 1px solid #c9d6f3;
                border-radius: 10px;
            }
            QLabel#sectionTitle {
                color: #2a3a5e;
                font-weight: 700;
                font-size: 12px;
            }
            QLabel#labelKey {
                color: #4a5a77;
                font-size: 11px;
                font-weight: 600;
            }
            QLabel#labelValue {
                color: #1a2335;
                font-size: 11px;
            }
            QTreeView {
                background: #ffffff;
                border: 1px solid #c9d6f3;
                border-radius: 8px;
                alternate-background-color: #f4f7ff;
                gridline-color: #dde6f7;
                color: #182033;
            }
            QTreeView::item {
                background: #ffffff;
                color: #182033;
            }
            QTreeView::item:alternate {
                background: #f4f7ff;
            }
            QHeaderView::section {
                background: #eff4ff;
                color: #2a3a5e;
                padding: 6px 8px;
                border: 1px solid #dde6f7;
            }
            """
        )

        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 14, 16, 14)

        header_text = QVBoxLayout()
        title = QLabel("Truck Expenditure Summary Report")
        title.setObjectName("headerTitle")
        subtitle = QLabel("Fleet Management System - Weekly Status Style")
        subtitle.setObjectName("headerSub")
        header_text.addWidget(title)
        header_text.addWidget(subtitle)
        header_text.addStretch()
        header_layout.addLayout(header_text)

        header_layout.addStretch()
        pill_wrap = QVBoxLayout()
        pill1 = QLabel("Summary")
        pill1.setObjectName("pill")
        pill2 = QLabel("Financial")
        pill2.setObjectName("pill")
        pill_wrap.addWidget(pill1, alignment=Qt.AlignmentFlag.AlignRight)
        pill_wrap.addWidget(pill2, alignment=Qt.AlignmentFlag.AlignRight)
        header_layout.addLayout(pill_wrap)

        layout.addWidget(header)

        info_card = QFrame()
        info_card.setObjectName("card")
        info_layout = QGridLayout(info_card)
        info_layout.setContentsMargins(14, 12, 14, 12)
        info_layout.setHorizontalSpacing(16)
        info_layout.setVerticalSpacing(8)

        def add_info(row, col, key, value):
            key_lbl = QLabel(key)
            key_lbl.setObjectName("labelKey")
            val_lbl = QLabel(value)
            val_lbl.setObjectName("labelValue")
            info_layout.addWidget(key_lbl, row, col * 2)
            info_layout.addWidget(val_lbl, row, col * 2 + 1)

        add_info(0, 0, "Report Name:", "Truck Expenditure Summary")
        add_info(0, 1, "Report Period:", "All time")
        add_info(1, 0, "Generated On:", QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm"))
        add_info(1, 1, "Total Trucks:", str(truck_count))
        add_info(2, 0, "Total Expenditure:", f"₵{total_expenditure:,.2f}")
        add_info(2, 1, "Highest Spend Truck:", f"{highest_truck} (₵{highest_amount:,.2f})")

        layout.addWidget(info_card)

        summary_row = QHBoxLayout()
        highlights = QFrame()
        highlights.setObjectName("card")
        highlights_layout = QVBoxLayout(highlights)
        highlights_layout.setContentsMargins(14, 12, 14, 12)
        highlights_title = QLabel("Weekly Activity Highlights")
        highlights_title.setObjectName("sectionTitle")
        highlights_layout.addWidget(highlights_title)
        highlights_layout.addWidget(QLabel("1. Highest spend truck: " + str(highest_truck)))
        highlights_layout.addWidget(QLabel("2. Total trucks reported: " + str(truck_count)))
        highlights_layout.addWidget(QLabel("3. Total expenditure: " + f"₵{total_expenditure:,.2f}"))

        notes = QFrame()
        notes.setObjectName("card")
        notes_layout = QVBoxLayout(notes)
        notes_layout.setContentsMargins(14, 12, 14, 12)
        notes_title = QLabel("Next Steps / Notes")
        notes_title.setObjectName("sectionTitle")
        notes_layout.addWidget(notes_title)
        notes_layout.addWidget(QLabel("1. Review outliers for unusual spending."))
        notes_layout.addWidget(QLabel("2. Verify receipts for top 3 vehicles."))
        notes_layout.addWidget(QLabel("3. Schedule follow-up maintenance where needed."))

        summary_row.addWidget(highlights)
        summary_row.addWidget(notes)
        layout.addLayout(summary_row)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Truck", "vehicle_plate"),
                ("Total Expenditure", "total_amount"),
            ],
            rows,
        )
        self.table.setModel(self.model)
        self.table.header().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        actions = QHBoxLayout()
        actions.addStretch()
        self.print_btn = QPushButton("Print")
        actions.addWidget(self.print_btn)
        layout.addLayout(actions)

        self.print_btn.clicked.connect(self.print_report)

    def print_report(self):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        dialog = QPrintDialog(printer, self)
        dialog.setWindowTitle("Print Truck Expenditure Report")
        if dialog.exec() != QPrintDialog.DialogCode.Accepted:
            return
        painter = QPainter(printer)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        page = printer.pageRect(QPrinter.Unit.DevicePixel)
        content = self.rect()
        if content.width() > 0 and content.height() > 0:
            scale = min(page.width() / content.width(), page.height() / content.height())
            painter.scale(scale, scale)
        self.render(painter)
        painter.end()
