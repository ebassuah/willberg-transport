from pathlib import Path

from PyQt6.QtGui import QIcon


BASE_DIR = Path(__file__).resolve().parent / "icons"


def icon_path(name: str, theme: str) -> Path:
    return BASE_DIR / theme / f"{name}.svg"


def load_icon(name: str, theme: str) -> QIcon:
    path = icon_path(name, theme)
    return QIcon(str(path))