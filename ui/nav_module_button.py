"""ui/nav_module_button.py — Entrée module avec pastille agent."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QPushButton

from apps.registry import AppSpec


class NavModuleButton(QPushButton):
    """Entrée module — icône + titre, pastille agent."""

    def __init__(self, spec: AppSpec, panel_idx: int, agent_id: str, parent=None):
        super().__init__(parent)
        self.app_id = spec.app_id
        self.panel_index = panel_idx
        self.agent_id = agent_id
        self.setText(f" {spec.icon}   {spec.title}")
        self.setObjectName("nav_module")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(36)
        if spec.description:
            self.setToolTip(f"{spec.description[:180]}\n— agent {agent_id}")
