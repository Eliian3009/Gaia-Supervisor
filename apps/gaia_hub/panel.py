"""Hub Ga-ia — chat, modèle, mode auto uniquement."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from apps.base import BaseAppPanel
from gaia_chat import GaiaChatPanel
from ui.controls import ToggleSwitch


class GaiaHubPanel(BaseAppPanel):
    APP_ID = "gaia_hub"
    TITLE = "Ga-ia"
    DESCRIPTION = "Conversation avec Ga-ia — modèle local et routage automatique."
    ICON = "✨"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        bar = QFrame()
        bar_lay = QHBoxLayout(bar)
        bar_lay.setContentsMargins(0, 0, 0, 8)

        auto_lbl = QLabel("Mode auto")
        auto_lbl.setStyleSheet("font-weight:600;")
        bar_lay.addWidget(auto_lbl)

        self._auto_toggle = ToggleSwitch(True)
        self._auto_toggle.setChecked(True)
        self._auto_toggle.setToolTip("Ga-ia choisit automatiquement le bon domaine (création, quotidien, connexion…)")
        bar_lay.addWidget(self._auto_toggle)

        hint = QLabel("Le choix du modèle est dans la barre du chat ci-dessous.")
        hint.setStyleSheet("color:#888; font-size:11px;")
        bar_lay.addWidget(hint, 1)

        self.body_layout.addWidget(bar)

        self._chat = GaiaChatPanel()
        self._chat.open_app_requested.connect(self.open_app_requested.emit)
        self._chat.preview_requested.connect(self.preview_requested.emit)
        self.body_layout.addWidget(self._chat, 1)

    def is_auto_mode(self) -> bool:
        return self._auto_toggle.isChecked()
