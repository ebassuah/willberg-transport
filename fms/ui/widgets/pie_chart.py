from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget


class PieChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = []
        self._colors = []
        self._total = 0
        self.setMinimumHeight(180)

    def set_data(self, data: list[tuple[str, float]], colors: list[str]):
        self._data = data
        self._colors = [QColor(c) for c in colors]
        self._total = sum(value for _, value in data) if data else 0
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        rect = self.rect().adjusted(10, 10, -10, -10)
        size = min(rect.width(), rect.height())
        pie_rect = QRectF(
            rect.center().x() - size / 2,
            rect.center().y() - size / 2,
            size,
            size,
        )

        if self._total <= 0:
            painter.setPen(QPen(QColor("#d1d5db"), 2))
            painter.setBrush(QColor("#f3f4f6"))
            painter.drawEllipse(pie_rect)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No data")
            return

        start_angle = 0
        for idx, (_, value) in enumerate(self._data):
            if value <= 0:
                continue
            angle = int(360 * value / self._total)
            color = self._colors[idx % len(self._colors)]
            painter.setBrush(color)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPie(pie_rect, start_angle * 16, angle * 16)
            start_angle += angle

        painter.setBrush(QColor("#ffffff"))
        painter.setPen(Qt.PenStyle.NoPen)
        inner = pie_rect.adjusted(size * 0.25, size * 0.25, -size * 0.25, -size * 0.25)
        painter.drawEllipse(inner)

        painter.setPen(QColor("#111827"))
        painter.drawText(
            inner,
            Qt.AlignmentFlag.AlignCenter,
            f"Total\n{int(self._total)}",
        )
