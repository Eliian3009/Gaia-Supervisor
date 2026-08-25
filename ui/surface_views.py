"""Vues de surface Ga-ia (refonte UI) — swap du stage selon le mode.

  chat     -> CenterStage (chat agentique existant)
  monitor  -> MonitoringDashboard (hardware temps réel existant)
  operate  -> OperateView (grille multi-agents)
  compose  -> ComposeView (canvas placeholder)

Palette ambre/glass conservée (styles via le thème existant).
"""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar,
    QStackedWidget, QVBoxLayout, QWidget,
)

from ui.center_stage import CenterStage
from ui.monitoring_dashboard import MonitoringDashboard


class OperateView(QFrame):
    """Console de pilotage : grille de cartes agents + barre d'actions."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("operate_view")
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        bar = QHBoxLayout()
        for label in ("+ agent", "■ stop", "↻ restart"):
            b = QLabel(label)
            b.setObjectName("operate_action")
            b.setFixedHeight(30)
            bar.addWidget(b)
        bar.addStretch(1)
        root.addLayout(bar)

        grid = QGridLayout()
        grid.setSpacing(12)
        agents = [("hermes", "RUN", 62), ("dsh", "RUN", 38), ("auto", "IDLE", 0)]
        positions = [(0, 0), (0, 1), (0, 2)]
        for (name, state, pct), (r, c) in zip(agents, positions):
            card = QFrame()
            card.setObjectName("operate_card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(12, 12, 12, 12)
            cl.addWidget(QLabel(f"{name}"))
            st = QLabel(state)
            st.setObjectName("operate_state")
            cl.addWidget(st)
            pb = QProgressBar()
            pb.setRange(0, 100)
            pb.setValue(pct)
            pb.setTextVisible(False)
            pb.setObjectName("operate_pb")
            cl.addWidget(pb)
            grid.addWidget(card, r, c)
        root.addLayout(grid)
        root.addStretch(1)


class ComposeView(QFrame):
    """Atelier visuel : canvas glisser-déposer des modules HERMES."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("compose_view")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        from ui.compose_canvas import ComposeCanvas
        self._canvas = ComposeCanvas()
        root.addWidget(self._canvas, 1)


class SurfaceStack(QStackedWidget):
    """Empile les 4 vues et expose un swap par mode de surface."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("surface_stack")
        self._views: dict[str, QWidget] = {}
        self._add("chat", CenterStage())
        self._add("monitor", MonitoringDashboard())
        self._add("operate", OperateView())
        self._add("compose", ComposeView())
        self.set_mode("chat")

    def _add(self, mode: str, widget: QWidget) -> None:
        self._views[mode] = widget
        self.addWidget(widget)

    def set_mode(self, mode: str) -> None:
        widget = self._views.get(mode, self._views["chat"])
        self.setCurrentWidget(widget)

    def view(self, mode: str) -> QWidget:
        return self._views.get(mode, self._views["chat"])
