"""Hub Ga-ia — chat, modèle, mode auto uniquement."""
from __future__ import annotations

from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from apps.base import BaseAppPanel
from gaia_chat import GaiaChatPanel
from ui.controls import ToggleSwitch


class GaiaHubPanel(BaseAppPanel):
    APP_ID = "gaia_hub"
    TITLE = "Ga-ia"
    DESCRIPTION = ""
    ICON = "✨"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._hide_module_chrome()
        self._build_ui()

    def _hide_module_chrome(self) -> None:
        """Masque l'en-tête module du shell — le chat fournit déjà modèle + saisie."""
        shell = self.findChild(QFrame, "module_shell")
        if shell is None:
            return
        header = shell.findChild(QFrame, "module_header")
        if header is not None:
            header.setVisible(False)
        body_wrap = shell.findChild(QFrame, "module_body_wrap")
        if body_wrap is not None:
            body_wrap.setStyleSheet("QFrame#module_body_wrap { border: none; }")

    def _build_ui(self) -> None:
        bar = QFrame()
        bar_lay = QHBoxLayout(bar)
        bar_lay.setContentsMargins(0, 0, 0, 4)

        auto_lbl = QLabel("Mode auto")
        auto_lbl.setStyleSheet("font-weight:600; font-size:12px;")
        bar_lay.addWidget(auto_lbl)

        self._auto_toggle = ToggleSwitch(True)
        self._auto_toggle.setChecked(True)
        self._auto_toggle.setToolTip(
            "Ga-ia choisit automatiquement le bon domaine (création, quotidien, connexion…)"
        )
        bar_lay.addWidget(self._auto_toggle)

        hint = QLabel("Modèle IA : sélecteur dans la barre du chat.")
        hint.setStyleSheet("color:#888; font-size:11px;")
        bar_lay.addWidget(hint, 1)

        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.addWidget(bar)

        self._chat = GaiaChatPanel()
        self._chat.open_app_requested.connect(self.open_app_requested.emit)
        self._chat.preview_requested.connect(self.preview_requested.emit)
        self.body_layout.addWidget(self._chat, 1)

        self.set_status("Chat prêt — mode auto activé.", True)

    def is_auto_mode(self) -> bool:
        return self._auto_toggle.isChecked()

    def refresh(self) -> None:
        self.set_status("Chat prêt.", True)
