"""Colonne inspecteur v3 — État + Créations, onglets thématisés."""
from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFrame, QTabWidget, QVBoxLayout

from ui.live_creations import LiveCreations
from ui.opal_v3_qss import inspector_column_qss
from ui.status_column import StatusColumn
from ui.themes import get_t


class InspectorColumn(QFrame):
    """Fusion StatusColumn + LiveCreations — chrome v3."""

    WIDTH = 300
    module_requested = pyqtSignal(str)

    def __init__(self, ping_fn=None, parent=None):
        super().__init__(parent)
        self.setObjectName("inspector_column")
        self.setMinimumWidth(self.WIDTH)
        self.setMaximumWidth(self.WIDTH)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._tabs = QTabWidget()
        self._tabs.setObjectName("inspector_tabs")
        self._tabs.setDocumentMode(True)
        self.status_column = StatusColumn(ping_fn=ping_fn)
        self.live_creations = LiveCreations()
        self._tabs.addTab(self.status_column, "⚡ État")
        self._tabs.addTab(self.live_creations, "🎨 Créations")
        root.addWidget(self._tabs, 1)
        self.status_column.module_requested.connect(self.module_requested.emit)
        self.setStyleSheet(inspector_column_qss(get_t()))

    def stop_timers(self) -> None:
        if hasattr(self.status_column, "stop_timers"):
            self.status_column.stop_timers()

    def apply_theme(self, panel: str, line: str) -> None:
        self.setStyleSheet(inspector_column_qss(get_t()))
        if hasattr(self.status_column, "apply_theme"):
            self.status_column.apply_theme(panel, line)

    def show_preview(self, text: str) -> None:
        if hasattr(self.status_column, "show_preview"):
            self.status_column.show_preview(text)
