"""ui/heatmap_widget.py — Heatmap des détecteurs."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QBrush
from PyQt6.QtWidgets import QWidget


class HeatmapWidget(QWidget):
    """Heatmap simple des dernières détections (bbox overlay)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(220, 160)
        self._events: list[dict] = []
        self._last_detection: dict | None = None

    def update_events(self, events: list[dict]) -> None:
        self._events = events[:6]
        if events:
            self._last_detection = events[0]
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#1a1a2e"))
        painter.setPen(QPen(QColor("#e94560")))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(10, 16, "V1600 Heatmap")
        if self._events:
            w, h = 200, 130
            x0, y0 = 10, 30
            painter.setPen(QPen(QColor("#0f3460"), 1))
            painter.drawRect(x0, y0, w, h)
            colors = {"person": "#e94560", "cat": "#00adb5", "dog": "#00adb5", "bird": "#4cc9f0", "car": "#f8961e"}
            for i, ev in enumerate(self._events[:6]):
                label = (ev.get("label") or "unknown")
                c = QColor(colors.get(label, "#533478"))
                painter.setBrush(QBrush(c))
                score = float(ev.get("score", 0.5))
                box_w = int(w * 0.3 * (0.5 + score / 2))
                box_h = int(h * 0.2 * (0.5 + score / 2))
                bx = x0 + int(w * 0.1) + (i * 25 % int(w - box_w))
                by = y0 + int(h * 0.1) + (i * 18 % int(h - box_h))
                painter.drawRoundedRect(bx, by, box_w, box_h, 4, 4)
                painter.setPen(QPen(c.darker(150)))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(bx + 2, by + 10, f"{label[:6]} {score:.1f}")
        else:
            painter.setPen(QPen(QColor("#533478")))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(20, 100, "No detections")
