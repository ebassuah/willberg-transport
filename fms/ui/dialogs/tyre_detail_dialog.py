from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTreeView

from fms.ui.table_model import SimpleTableModel


class TyreDetailDialog(QDialog):
    def __init__(self, tyre, fitments, inspections, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Tyre Details - {tyre.get('tyre_code')}")
        self.resize(700, 500)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Fitment History"))

        self.fitment_table = QTreeView()
        self.fitment_model = SimpleTableModel(
            [
                ("Vehicle", "plate_number"),
                ("Position", "axle_position"),
                ("Fitted", "fitted_at"),
                ("Fitted Odo", "fitted_odometer_km"),
                ("Removed", "removed_at"),
                ("Removed Odo", "removed_odometer_km"),
                ("Reason", "removal_reason"),
            ],
            fitments,
        )
        self.fitment_table.setModel(self.fitment_model)
        self.fitment_table.header().setStretchLastSection(True)
        self.fitment_table.setAlternatingRowColors(True)
        layout.addWidget(self.fitment_table)

        layout.addWidget(QLabel("Inspections"))
        self.inspection_table = QTreeView()
        self.inspection_model = SimpleTableModel(
            [
                ("Date", "inspection_date"),
                ("Tread (mm)", "tread_depth_mm"),
                ("Pressure", "pressure_psi"),
                ("Condition", "condition"),
                ("Notes", "notes"),
            ],
            inspections,
        )
        self.inspection_table.setModel(self.inspection_model)
        self.inspection_table.header().setStretchLastSection(True)
        self.inspection_table.setAlternatingRowColors(True)
        layout.addWidget(self.inspection_table)
