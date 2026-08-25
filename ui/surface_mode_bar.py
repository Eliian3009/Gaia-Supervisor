"""Barre de modes de surface Ga-ia (refonte UI).

4 modes inspirés des 5 types d'UI agentiques :
  - chat     (Converse)  : cœur chat agentique (CenterStage existant)
  - monitor  (Monitor)   : poste de commandement (status_column / monitoring)
  - operate  (Operate)   : console de pilotage multi-agents
  - compose  (Compose)   : atelier visuel (canvas)

Séparé du ModeSwitch novice/expert (qui gère la bascule Simple <-> Expert).
Palette ambre/glass conservée (aucun changement de thème).
"""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QButtonGroup, QHBoxLayout, QWidget

from ui.amber_glass_pill import AmberGlassPillButton
from ui.pill_metrics import TAB_RELIEF
from ui.ui_typography import chrome_font

SURFACE_MODES = [
    ("chat", "💬", "Chat"),
    ("monitor", "📊", "Monitor"),
    ("operate", "🎛", "Operate"),
    ("compose", "🧩", "Compose"),
]


class SurfaceModeBar(QWidget):
    """Barre de 4 boutons de mode de surface (amber/glass)."""

    surface_mode_changed = pyqtSignal(str)

    def __init__(self, initial: str = "chat", parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("surface_mode_bar")
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        self._buttons: dict[str, AmberGlassPillButton] = {}
        for mode, icon, label in SURFACE_MODES:
            btn = AmberGlassPillButton(f"{icon} {label}", relief=TAB_RELIEF)
            btn.setCheckable(True)
            btn.setFont(chrome_font(10, weight=QFont.Weight.DemiBold))
            btn.setObjectName(f"surface_mode_{mode}")
            btn.clicked.connect(lambda _checked, m=mode: self._select(m, emit=True))
            self._group.addButton(btn)
            self._buttons[mode] = btn
            lay.addWidget(btn)
        self._select(initial, emit=False)

    def _select(self, mode: str, *, emit: bool) -> None:
        for m, btn in self._buttons.items():
            btn.setChecked(m == mode)
        if emit:
            self.surface_mode_changed.emit(mode)

    def set_mode(self, mode: str, *, emit: bool = False) -> None:
        if mode in self._buttons:
            self._select(mode, emit=emit)

    def mode(self) -> str:
        for m, btn in self._buttons.items():
            if btn.isChecked():
                return m
        return "chat"
