from PyQt6.QtCore import QAbstractTableModel, Qt, QModelIndex


class SimpleTableModel(QAbstractTableModel):
    MONEY_KEYS = {
        "amount",
        "total_amount",
        "purchase_cost",
        "fuel_mtd",
        "expenditure_mtd",
        "expenditure_per_vehicle",
    }
    CURRENCY_SYMBOL = "₵"

    def __init__(self, headers: list[str], rows: list[dict]):
        super().__init__()
        self._headers = headers
        self._rows = rows

    def rowCount(self, parent=QModelIndex()):
        return len(self._rows)

    def columnCount(self, parent=QModelIndex()):
        return len(self._headers)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or role != Qt.ItemDataRole.DisplayRole:
            return None
        row = self._rows[index.row()]
        key = self._headers[index.column()][1]
        value = row.get(key, "")
        if value is None:
            return ""
        if key in self.MONEY_KEYS:
            try:
                number = float(value)
                return f"{self.CURRENCY_SYMBOL}{number:,.2f}"
            except (TypeError, ValueError):
                return str(value)
        return str(value)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        if orientation == Qt.Orientation.Horizontal:
            return self._headers[section][0]
        return str(section + 1)

    def set_rows(self, rows: list[dict]):
        self.beginResetModel()
        self._rows = rows
        self.endResetModel()
