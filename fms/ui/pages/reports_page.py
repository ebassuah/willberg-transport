from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QPushButton

from fms.ui.icon_loader import load_icon


class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Reports")
        title.setObjectName("pageTitle")
        header.addWidget(title)
        header.addStretch()
        self.export_btn = QPushButton("Export CSV")
        header.addWidget(self.export_btn)
        layout.addLayout(header)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.addWidget(QLabel("Reports placeholder: add filters and export options here."))
        layout.addWidget(panel)

    def update_icons(self, theme: str):
        self.export_btn.setIcon(load_icon("export", theme))
