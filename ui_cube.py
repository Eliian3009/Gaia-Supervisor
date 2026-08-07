"""ui_cube.py — Accueil Gaia-Opal (mode novice = chat Ga-ia)."""
from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget

from ui.novice_home import NoviceHome


class CubeHome(QWidget):
    """Point d'entrée novice — interface chat plein écran."""

    open_app_requested = pyqtSignal(str)
    preview_requested = pyqtSignal(str)
    mode_change_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        from PyQt6.QtWidgets import QVBoxLayout

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self._home = NoviceHome()
        self._home.open_app_requested.connect(self.open_app_requested.emit)
        self._home.preview_requested.connect(self.preview_requested.emit)
        self._home.mode_change_requested.connect(self.mode_change_requested.emit)
        lay.addWidget(self._home)

    def stop(self) -> None:
        self._home.stop()

    def sync_ui_mode(self, mode: str) -> None:
        self._home.sync_mode(mode)

    def apply_theme(self) -> None:
        if hasattr(self._home, "apply_theme"):
            self._home.apply_theme()
