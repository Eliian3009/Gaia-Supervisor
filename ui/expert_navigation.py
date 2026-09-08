"""ui/expert_navigation.py — Navigation 2 niveaux pour le shell expert."""
from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame

from ui.nav_two_tier import NavTwoTier
from apps.registry import panel_index
from core.interaction_observer import nav_sub_tab


class ExpertNavigation(QFrame):
    """Navigation 2 niveaux pour le shell expert."""

    sub_tab_selected = pyqtSignal(str, object)
    auto_toggled = pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._nav_two_tier = NavTwoTier(initial_main="Ga-ia")
        self._nav_two_tier.sub_tab_selected.connect(self.sub_tab_selected.emit)
        self._nav_two_tier.auto_toggled.connect(self.auto_toggled.emit)

    def set_main_tab(self, name: str) -> None:
        self._nav_two_tier.set_main_tab(name)

    def get_nav_two_tier(self) -> NavTwoTier:
        return self._nav_two_tier
