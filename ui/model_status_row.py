"""ui/model_status_row.py — Ligne modèle avec pastille verte/rouge."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from ui.color_constants import C_ERR, C_MUTED, C_OK


class ModelStatusRow(QFrame):
    """Ligne modèle avec pastille verte (actif) ou rouge (inactif)."""

    def __init__(self, label: str, model_id: str, parent=None):
        super().__init__(parent)
        self.setObjectName("model_status_card")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 5, 8, 5)
        lay.setSpacing(8)
        self._dot = QLabel("●")
        self._dot.setFixedWidth(14)
        self._dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name = QLabel(label)
        self._name.setStyleSheet("color: inherit; font-size: 11px;")
        self._name.setWordWrap(True)
        self._id = QLabel(model_id)
        self._id.setStyleSheet(f"color:{C_MUTED}; font-size: 9px;")
        self._id.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._id.setWordWrap(True)
        text_col = QVBoxLayout()
        text_col.setContentsMargins(0, 0, 0, 0)
        text_col.setSpacing(0)
        text_col.addWidget(self._name)
        lay.addWidget(self._dot)
        lay.addLayout(text_col, 1)
        lay.addWidget(self._id, 1)
        self.set_active(False)

    def set_active(self, active: bool) -> None:
        color = C_OK if active else C_ERR
        self.setProperty("active", active)
        self.style().unpolish(self)
        self.style().polish(self)
        self._dot.setStyleSheet(f"color:{color}; font-size: 11px;")
        self._name.setStyleSheet(
            f"color:{'inherit' if active else C_MUTED}; font-size: 11px; font-weight:{'600' if active else '400'};"
        )
