"""Hub Ga-ia — chat intégré (chrome shell = auto + agents)."""
from __future__ import annotations

from apps.base import BaseAppPanel
from gaia_chat import GaiaChatPanel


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
        """Masque l'en-tête module du shell — une seule barre chat (modèle)."""
        from PyQt6.QtWidgets import QFrame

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
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(0)

        self._chat = GaiaChatPanel(embedded=True)
        self._chat.open_app_requested.connect(self.open_app_requested.emit)
        self._chat.preview_requested.connect(self.preview_requested.emit)
        self.body_layout.addWidget(self._chat, 1)

        self.set_status("Chat prêt.", True)

    def is_auto_mode(self) -> bool:
        """Routage auto géré par le chrome shell (ShellHeader.auto_toggle)."""
        return True

    def refresh(self) -> None:
        self.set_status("Chat prêt.", True)
