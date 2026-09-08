"""ui/metric_row.py — Barre de charge CPU / RAM / GPU."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QProgressBar, QWidget

from ui.color_constants import C_ACCENT, C_ERR, C_MUTED, C_WARN


def _pct_bar_color(pct: int | None) -> str:
    if pct is None:
        return C_MUTED
    if pct >= 90:
        return C_ERR
    if pct >= 75:
        return C_WARN
    return C_ACCENT


class MetricRow(QWidget):
    """Barre de charge CPU / RAM / GPU."""

    def __init__(self, icon: str, label: str, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self._icon = QLabel(icon)
        self._icon.setFixedWidth(18)
        self._lbl = QLabel(label)
        self._lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px; min-width:52px;")
        self._bar = QProgressBar()
        self._bar.setRange(0, 100)
        self._bar.setValue(0)
        self._bar.setTextVisible(False)
        self._bar.setFixedHeight(6)
        self._pct = QLabel("—")
        self._pct.setFixedWidth(34)
        self._pct.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._pct.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
        lay.addWidget(self._icon)
        lay.addWidget(self._lbl)
        lay.addWidget(self._bar, 1)
        lay.addWidget(self._pct)

    def set_value(self, pct: int | None, extra: str = "") -> None:
        if pct is None:
            self._bar.setValue(0)
            self._pct.setText(extra or "—")
            self._pct.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
            return
        v = max(0, min(100, int(pct)))
        self._bar.setValue(v)
        color = _pct_bar_color(v)
        self._bar.setStyleSheet(
            f"QProgressBar::chunk {{ background: {color}; border-radius: 4px; }}"
        )
        self._pct.setText(f"{v}%")
        self._pct.setStyleSheet(f"color:{color}; font-size:9px; font-weight:600;")
