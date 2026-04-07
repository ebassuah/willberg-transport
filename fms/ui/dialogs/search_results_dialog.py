from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTreeView
from PyQt6.QtCore import pyqtSignal

from fms.ui.table_model import SimpleTableModel


class SearchResultsDialog(QDialog):
    result_selected = pyqtSignal(dict)

    def __init__(self, query: str, rows: list[dict], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Search Results")
        self.setMinimumSize(720, 420)
        self._rows = rows

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Results for: {query}"))

        self.table = QTreeView()
        self.model = SimpleTableModel(
            [
                ("Section", "section"),
                ("Match", "match"),
                ("Details", "details"),
            ],
            rows,
        )
        self.table.setModel(self.model)
        self.table.header().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.table.doubleClicked.connect(self._on_double_click)

    def _on_double_click(self, index):
        if not index.isValid():
            return
        row = self._rows[index.row()]
        self.result_selected.emit(row)
        self.accept()
