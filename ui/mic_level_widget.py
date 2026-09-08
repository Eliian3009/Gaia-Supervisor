"""ui/mic_level_widget.py — Indicateur visuel du micro."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QWidget


class MicLevelWidget(QWidget):
    """Indicateur visuel simple quand le micro est actif."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._level = 0
        self._active = False
        self.setMinimumHeight(120)

    def set_active(self, on: bool) -> None:
        self._active = on
        self.update()

    def set_level(self, level: float) -> None:
        self._level = max(0.0, min(1.0, level))
        self.update()

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(0, 0, w, h, QColor("#0f172a"))
        if not self._active:
            p.setPen(QColor("#64748b"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Micro désactivé")
            p.end()
            return
        bars = 12
        bw = max(8, (w - 40) // bars)
        for i in range(bars):
            x = 20 + i * (bw + 4)
            bh = int((h - 40) * (0.15 + self._level * (0.5 + (i % 3) * 0.12)))
            p.fillRect(x, h - 20 - bh, bw, bh, QColor("#14b8a6"))
        p.setPen(QColor("#94a3b8"))
        p.drawText(0, 16, w, 24, Qt.AlignmentFlag.AlignCenter, "Micro actif — parlez")
        p.end()
