"""Jauges matériel — arc circulaire + pastille fréquence (style Hardware Monitoring)."""
from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ui.amber_glass import theme_accent
from ui.color_constants import C_INK, C_LINE, C_MUTED, C_PANEL2
from ui.card_styles import sync_from_theme
from ui.ui_typography import chrome_font


class ArcGauge(QWidget):
    """Jauge circulaire — pourcentage au centre."""

    def __init__(self, size: int = 88, parent=None):
        super().__init__(parent)
        self._value: Optional[int] = None
        self._size = size
        self._accent_override: str | None = None
        self.setFixedSize(size, size)

    def set_accent(self, color: str) -> None:
        self._accent_override = color
        self.update()

    def set_value(self, pct: Optional[int]) -> None:
        self._value = None if pct is None else max(0, min(100, int(pct)))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        sync_from_theme()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(6, 6, self.width() - 12, self.height() - 12)
        track = QColor(C_LINE)
        track.setAlpha(120)
        accent = QColor(self._accent_override or theme_accent())
        fill = QColor(C_PANEL2)
        fill.setAlpha(235)

        # Halo doux
        halo = QColor(accent)
        halo.setAlpha(22)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawEllipse(rect.adjusted(-2, -2, 2, 2))

        painter.setBrush(fill)
        painter.drawEllipse(rect)

        pen_track = QPen(track, 6.5)
        pen_track.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_track)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(rect.toRect(), 0, 360 * 16)

        if self._value is not None and self._value > 0:
            span = int(360 * 16 * self._value / 100)
            glow_pen = QPen(accent, 9.0)
            glow_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            glow_c = QColor(accent)
            glow_c.setAlpha(45)
            glow_pen.setColor(glow_c)
            painter.setPen(glow_pen)
            painter.drawArc(rect.toRect(), 90 * 16, -span)

            pen_val = QPen(accent, 6.5)
            pen_val.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen_val)
            painter.drawArc(rect.toRect(), 90 * 16, -span)

        painter.setPen(QColor(C_INK))
        font = chrome_font(14, weight=QFont.Weight.Bold)
        painter.setFont(font)
        text = "—" if self._value is None else f"{self._value} %"
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


class FreqBadge(QFrame):
    """Pastille fréquence (MHz)."""

    def __init__(self, title: str = "Fréquence NPU", parent=None):
        super().__init__(parent)
        self.setObjectName("freq_badge")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(2)
        self._title = QLabel(title)
        self._title.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
        self._value = QLabel("—")
        self._value.setFont(chrome_font(13, weight=QFont.Weight.Bold))
        self._value.setStyleSheet(f"color:{C_INK};")
        lay.addWidget(self._title)
        lay.addWidget(self._value)

    def set_freq_mhz(self, mhz: Optional[int]) -> None:
        self._value.setText("—" if mhz is None else f"{mhz} MHz")


class NpuMonitorCard(QFrame):
    """Bloc NPU — jauge circulaire + fréquence (réf. Hardware Monitoring)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("npu_monitor_card")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 4, 0, 8)
        root.setSpacing(6)
        title = QLabel("Utilisation NPU")
        title.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        root.addWidget(title)
        row = QHBoxLayout()
        row.setSpacing(8)
        self._gauge = ArcGauge(84)
        self._freq = FreqBadge()
        row.addWidget(self._gauge)
        row.addWidget(self._freq, 1)
        root.addLayout(row)

    def set_values(self, pct: Optional[int], freq_mhz: Optional[int]) -> None:
        self._gauge.set_value(pct)
        self._freq.set_freq_mhz(freq_mhz)

    def set_accent(self, color: str) -> None:
        self._gauge.set_accent(color)
