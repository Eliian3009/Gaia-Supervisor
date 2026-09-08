"""ui/nav_quick_button.py — Pastille accès rapide."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QPushButton

from apps.registry import AppSpec
from ui.agent_tokens import color_for_agent


class NavQuickButton(QPushButton):
    """Pastille accès rapide — une par agent."""

    def __init__(self, spec: AppSpec, panel_idx: int, agent_id: str, parent=None):
        super().__init__(parent)
        self.app_id = spec.app_id
        self.panel_index = panel_idx
        self.agent_id = agent_id
        self.setText(f"{spec.icon}")
        self.setObjectName("nav_quick")
        self.setCheckable(True)
        self.setFixedSize(40, 40)
        self.setToolTip(f"{spec.title} · {agent_id}")
        c = color_for_agent(agent_id)
        self.setStyleSheet(
            f"QPushButton#nav_quick {{ border: 1px solid {c}66; border-radius: 10px; "
            f"font-size: 16px; background: {c}18; }}"
            f"QPushButton#nav_quick:checked {{ background: {c}44; border-color: {c}; }}"
            f"QPushButton#nav_quick:hover {{ border-color: {c}; }}"
        )
