from pathlib import Path

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QPushButton
from PyQt6.QtCore import QUrl

try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    from PyQt6.QtWebEngineCore import QWebEngineSettings
except Exception:  # pragma: no cover - optional runtime dependency
    QWebEngineView = None

from fms.ui.icon_loader import load_icon


class MapPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Map")
        title.setObjectName("pageTitle")
        header.addWidget(title)
        header.addStretch()
        self.refresh_btn = QPushButton("Refresh")
        header.addWidget(self.refresh_btn)
        layout.addLayout(header)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)

        if QWebEngineView is None:
            panel_layout.addWidget(QLabel("Install PyQt6-WebEngine to view the map."))
        else:
            view = QWebEngineView()
            html_path = Path(__file__).with_name("map.html")
            settings = view.settings()
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
            view.load(QUrl.fromLocalFile(str(html_path)))
            panel_layout.addWidget(view)

        layout.addWidget(panel)

    def update_icons(self, theme: str):
        self.refresh_btn.setIcon(load_icon("refresh", theme))
