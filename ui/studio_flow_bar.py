"""Barre de flux Studio V94 — Image / 3D / Rêves / Voix / Unreal.

S’insère dans les panneaux existants. Ne remplace pas NavTwoTier.
"""
from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton

from core.studio_v94 import STUDIO_V94_STEPS
from ui.amber_glass import theme_accent


class StudioFlowBar(QFrame):
    """Pills de parcours V94 — émet step_requested(app_id)."""

    step_requested = pyqtSignal(str)

    def __init__(self, active_app_id: str = "creation_hub", parent=None):
        super().__init__(parent)
        self.setObjectName("studio_flow_bar")
        accent = theme_accent().name()
        self.setStyleSheet(
            f"""
            QFrame#studio_flow_bar {{
                background: transparent;
                border: none;
            }}
            QLabel#studio_flow_title {{
                color: {accent};
                font-size: 11px;
                font-weight: 700;
            }}
            QPushButton[studioStep="true"] {{
                padding: 4px 10px;
                border-radius: 12px;
                border: 1px solid {accent};
                color: {accent};
                background: transparent;
            }}
            QPushButton[studioStep="true"]:checked {{
                background: {accent};
                color: #1a1008;
            }}
            """
        )
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 4)
        lay.setSpacing(6)
        title = QLabel("Studio V94")
        title.setObjectName("studio_flow_title")
        lay.addWidget(title)
        self._buttons: dict[str, QPushButton] = {}
        for app_id, label, icon in STUDIO_V94_STEPS:
            btn = QPushButton(f"{icon} {label}")
            btn.setObjectName(f"studio_step_{app_id}")
            btn.setProperty("studioStep", True)
            btn.setCheckable(True)
            btn.setToolTip(f"Ouvrir {label} ({app_id})")
            btn.clicked.connect(lambda _c=False, a=app_id: self.step_requested.emit(a))
            self._buttons[app_id] = btn
            lay.addWidget(btn)
        lay.addStretch(1)
        self.set_active(active_app_id)

    def set_active(self, app_id: str) -> None:
        for aid, btn in self._buttons.items():
            btn.setChecked(aid == app_id)


def attach_studio_flow(panel, active_app_id: str) -> StudioFlowBar:
    """Insère la barre en tête du body d’un BaseAppPanel."""
    bar = StudioFlowBar(active_app_id)
    bar.step_requested.connect(panel.open_app_requested.emit)
    panel.body_layout.insertWidget(0, bar)
    panel.studio_flow_bar = bar
    return bar
