"""Zone centrale expert v3 — agent badge + titre module visible."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QStackedWidget, QVBoxLayout, QWidget

from apps.registry import get_app, list_apps
from core.agents import agent_for_app
from core.gaia_common import GAIA_VERSION
from ui.agent_tokens import agent_badge_style
from ui.pill_metrics import (
    CHAT_STAGE_APPS,
    CHROME_HEADER_H,
    CHROME_ROW_MARGINS,
    TAB_SPACING,
)


class CenterStage(QFrame):
    """Colonne centrale — chrome v3 + QStackedWidget des panneaux."""

    panel_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("center_stage")
        self._apps = list_apps()
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._topbar = QFrame()
        self._topbar.setObjectName("center_topbar")
        self._topbar.setFixedHeight(CHROME_HEADER_H)
        top_lay = QHBoxLayout(self._topbar)
        top_lay.setContentsMargins(*CHROME_ROW_MARGINS)
        top_lay.setSpacing(TAB_SPACING)

        left_col = QVBoxLayout()
        left_col.setSpacing(2)
        self._crumb = QLabel("Gaia")
        self._crumb.setObjectName("center_crumb")
        self._module_title = QLabel("—")
        self._module_title.setObjectName("center_module_title")
        left_col.addWidget(self._crumb)
        left_col.addWidget(self._module_title)
        top_lay.addLayout(left_col, 1)

        self._agent_badge = QLabel("")
        self._agent_badge.setObjectName("center_agent_badge")
        self._agent_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_lay.addWidget(self._agent_badge, 0, Qt.AlignmentFlag.AlignVCenter)

        right_col = QVBoxLayout()
        right_col.setSpacing(2)
        self._module_hint = QLabel("")
        self._module_hint.setObjectName("center_module_hint")
        self._module_hint.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._module_hint.setWordWrap(True)
        self._version_badge = QLabel(f"v{GAIA_VERSION}")
        self._version_badge.setObjectName("center_version_badge")
        self._version_badge.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        right_col.addWidget(self._module_hint)
        right_col.addWidget(self._version_badge)
        top_lay.addLayout(right_col, 1)

        root.addWidget(self._topbar)

        self._accent_line = QFrame()
        self._accent_line.setObjectName("center_accent_line")
        self._accent_line.setFixedHeight(2)
        root.addWidget(self._accent_line)

        self._stack = QStackedWidget()
        self._stack.setObjectName("panels")
        root.addWidget(self._stack, 1)

    @property
    def stack(self) -> QStackedWidget:
        return self._stack

    def add_panel(self, widget: QWidget) -> None:
        self._stack.addWidget(widget)

    def set_current_index(self, index: int) -> None:
        if index < 0 or index >= self._stack.count():
            return
        self._stack.setCurrentIndex(index)
        self._update_chrome(index)
        self.panel_changed.emit(index)

    def current_index(self) -> int:
        return self._stack.currentIndex()

    def _update_chrome(self, index: int) -> None:
        if index < 0 or index >= len(self._apps):
            return
        spec = self._apps[index]
        agent = agent_for_app(spec.app_id)
        self._crumb.setText(f"Gaia  ·  {agent.icon} {agent.label}")
        self._module_title.setText(f"{spec.icon}  {spec.title}")
        self._module_hint.setText(spec.description[:120] if spec.description else "")
        # L'agent est déjà le deuxième niveau du fil d'Ariane. Le répéter
        # en badge n'apporte aucun contexte et surcharge le header.
        self._agent_badge.clear()
        self._agent_badge.hide()
        chat_like = spec.app_id in CHAT_STAGE_APPS
        self._topbar.setVisible(not chat_like)
        self._accent_line.setVisible(not chat_like)

    def set_topbar_visible(self, visible: bool) -> None:
        self._topbar.setVisible(visible)
        self._accent_line.setVisible(visible)

    def apply_theme(self, panel: str, line: str) -> None:
        from ui.card_styles import center_stage_qss, sync_from_theme

        sync_from_theme()
        self.setStyleSheet(center_stage_qss(panel, line))
