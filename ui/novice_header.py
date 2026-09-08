"""ui/novice_header.py — En-tête du mode novice."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel

from core.gaia_common import GAIA_VERSION
from ui.controls import ModeSwitch, ToggleSwitch
from core.ui_mode import MODE_NOVICE


class NoviceHeader(QFrame):
    """En-tête du mode novice — brand, version, autopilot, mode."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("novice_header")
        self.setFixedHeight(52)
        hl = QHBoxLayout(self)
        hl.setContentsMargins(16, 8, 16, 8)
        brand = QLabel("🧊 Ga-ia")
        brand.setStyleSheet("font-size:18px; font-weight:700; color:#5eead4;")
        hl.addWidget(brand)
        ver = QLabel(f"v{GAIA_VERSION}")
        ver.setStyleSheet("color:#94a3b8; font-size:11px; font-weight:600; padding-bottom:2px;")
        hl.addWidget(ver, 0, Qt.AlignmentFlag.AlignBottom)
        hl.addStretch()

        auto_row = QHBoxLayout()
        auto_row.setSpacing(8)
        auto_lbl = QLabel("Autonome")
        auto_lbl.setStyleSheet("color:#94a3b8; font-size:11px; font-weight:600;")
        auto_lbl.setToolTip("Autopilot — exécute des objectifs pour vous")
        auto_row.addWidget(auto_lbl)
        self.auto_toggle = ToggleSwitch(False)
        auto_row.addWidget(self.auto_toggle)
        hl.addLayout(auto_row)

        self.mode_switch = ModeSwitch(MODE_NOVICE)
        hl.addWidget(self.mode_switch)
