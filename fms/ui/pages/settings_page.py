from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QFormLayout,
    QLineEdit,
    QPushButton,
)

from fms.ui.icon_loader import load_icon


class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Settings")
        title.setObjectName("pageTitle")
        header.addWidget(title)
        header.addStretch()
        self.save_btn = QPushButton("Save")
        header.addWidget(self.save_btn)
        layout.addLayout(header)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QFormLayout(panel)
        panel_layout.addRow("Company Name", QLineEdit())
        panel_layout.addRow("Default Depot", QLineEdit())
        panel_layout.addRow("Timezone", QLineEdit())
        panel_layout.addRow("Support Email", QLineEdit())
        layout.addWidget(panel)

    def update_icons(self, theme: str):
        self.save_btn.setIcon(load_icon("save", theme))
