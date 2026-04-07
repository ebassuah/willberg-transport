from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTreeView,
    QFileDialog,
    QMessageBox,
)
import csv
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtCore import QSortFilterProxyModel

from fms.repos.expenditure_summary_repo import ExpenditureSummaryRepo
from fms.ui.table_model import SimpleTableModel
from fms.ui.dialogs.truck_expenditure_report_dialog import TruckExpenditureReportDialog
from fms.ui.icon_loader import load_icon


class TruckExpenditureSummaryPage(QWidget):
    data_changed = pyqtSignal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.repo = ExpenditureSummaryRepo(db)

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.report_btn = QPushButton("Report")
        toolbar.addWidget(self.report_btn)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Truck", "vehicle_plate"),
                ("Total Expenditure", "total_amount"),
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

        self.report_btn.clicked.connect(self.show_report)

        self.refresh()

    def refresh(self):
        rows = [dict(row) for row in self.repo.summary_by_truck()]
        self.model.set_rows(rows)

    def apply_filter(self, text: str):
        self.proxy.setFilterFixedString(text)

    def show_report(self):
        rows = [dict(row) for row in self.repo.summary_by_truck()]
        dialog = TruckExpenditureReportDialog(rows, self)
        dialog.exec()

    def _build_report_html(self, rows):
        html_rows = []
        for row in rows:
            truck = row.get("vehicle_plate", "")
            total = row.get("total_amount", 0)
            html_rows.append(
                f"<tr><td>{truck}</td><td style='text-align:right;'>{total}</td></tr>"
            )
        table_body = "\n".join(html_rows)
        return f"""
        <html>
        <head>
          <style>
            body {{ font-family: Arial, sans-serif; color: #111; }}
            h2 {{ margin: 0 0 12px 0; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #444; padding: 8px; font-size: 12px; }}
            th {{ background: #f0f0f0; text-align: left; }}
          </style>
        </head>
        <body>
          <h2>Truck Expenditure Summary</h2>
          <table>
            <thead>
              <tr><th>Truck</th><th>Total Expenditure</th></tr>
            </thead>
            <tbody>
              {table_body}
            </tbody>
          </table>
        </body>
        </html>
        """

    def update_icons(self, theme: str):
        self.report_btn.setIcon(load_icon("export", theme))
