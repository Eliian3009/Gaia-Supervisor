"""ui_cube.py — Accueil Gaia-Opal (interface minimaliste = chat Ga-ia)."""
from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget

from ui.gaia_minimal import GaiaMinimalShell


class CubeHome(QWidget):
    """Point d'entrée — interface minimaliste plein écran."""

    open_app_requested = pyqtSignal(str)
    preview_requested = pyqtSignal(str)
    mode_change_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        from PyQt6.QtWidgets import QVBoxLayout

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self._home = GaiaMinimalShell()
        self._home.open_app_requested.connect(self.open_app_requested.emit)
        self._home.preview_requested.connect(self.preview_requested.emit)
        self._home.mode_change_requested.connect(self.mode_change_requested.emit)
        lay.addWidget(self._home)

    def stop(self) -> None:
        self._home.stop()

    def sync_ui_mode(self, mode: str) -> None:
        self._home.sync_mode(mode)

    def set_shell_chrome_visible(self, visible: bool) -> None:
        self._home.set_shell_chrome_visible(visible)

    def apply_theme(self) -> None:
        self._home.apply_theme()
