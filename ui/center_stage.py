"""Zone centrale expert — barre contexte + pile de modules."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QStackedWidget, QVBoxLayout, QWidget

from apps.registry import expert_nav_groups, get_app, list_apps
from core.gaia_common import GAIA_VERSION
from ui.card_styles import C_ACCENT, C_MUTED, center_stage_qss, sync_from_theme


def _group_for_app(app_id: str) -> str:
    for title, specs in expert_nav_groups():
        for spec in specs:
            if spec.app_id == app_id:
                return title
    return "Modules"


class CenterStage(QFrame):
    """Colonne centrale — chrome + QStackedWidget des panneaux."""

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
        self._topbar.setFixedHeight(40)
        top_lay = QHBoxLayout(self._topbar)
        top_lay.setContentsMargins(16, 6, 16, 6)
        top_lay.setSpacing(12)

        crumb_col = QVBoxLayout()
        crumb_col.setSpacing(2)
        self._crumb = QLabel("Gaia")
        self._crumb.setObjectName("center_crumb")
        self._module_title = QLabel("—")
        self._module_title.setObjectName("center_module_title")
        self._module_title.setVisible(False)
        crumb_col.addWidget(self._crumb)
        crumb_col.addWidget(self._module_title)
        top_lay.addLayout(crumb_col, 1)

        self._module_hint = QLabel("")
        self._module_hint.setObjectName("center_module_hint")
        self._module_hint.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._module_hint.setWordWrap(True)
        self._module_hint.setVisible(False)
        top_lay.addWidget(self._module_hint, 1)

        self._version_badge = QLabel(f"v{GAIA_VERSION}")
        self._version_badge.setObjectName("center_version_badge")
        self._version_badge.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._version_badge.setVisible(False)
        top_lay.addWidget(self._version_badge, 0, Qt.AlignmentFlag.AlignTop)

        root.addWidget(self._topbar)

        accent = QFrame()
        accent.setObjectName("center_accent_line")
        accent.setFixedHeight(2)
        root.addWidget(accent)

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
        group = _group_for_app(spec.app_id)
        self._crumb.setText(f"Gaia  ·  {group}  ·  {spec.icon} {spec.title}")

    def apply_theme(self, panel: str, line: str) -> None:
        sync_from_theme()
        self.setStyleSheet(center_stage_qss(panel, line))
