"""Disposition des 5 concepts UI unifiée — applique la structure au shell expert."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from apps.registry import AppSpec, panel_index
from core.agents import get_agent, ui_agents
from core.agents.nav import agent_nav_groups
from core.ui_concept import CONCEPT_SLUGS
from ui.agent_tokens import agent_pill_qss, color_for_agent

_CONCEPT_ACCENTS = {
    "chat-first": "#25d36e",
    "hub-tuiles": "#0078d7",
    "rail-contextuel": "#f09040",
    "onglets-recherche": "#674ea7",
    "flux-unique": "#008080",
}


def concept_accent(slug: str) -> str:
    return _CONCEPT_ACCENTS.get(slug, "#f09040")


class ZoneSideRail(QFrame):
    """Rail vertical 52 px — concept 3 (5 zones)."""

    zone_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("zone_side_rail")
        self.setFixedWidth(52)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 8, 4, 8)
        lay.setSpacing(6)
        self._buttons: dict[str, QPushButton] = {}
        for agent in ui_agents():
            btn = QPushButton(agent.icon)
            btn.setObjectName(f"zone_rail_{agent.id}")
            btn.setToolTip(agent.label)
            btn.setCheckable(True)
            btn.setFixedSize(44, 44)
            c = color_for_agent(agent.id)
            btn.setStyleSheet(
                f"QPushButton {{ border: 1px solid {c}88; border-radius: 8px; "
                f"font-size: 18px; background: {c}22; }}"
                f"QPushButton:checked {{ background: {c}; border-color: {c}; }}"
            )
            btn.clicked.connect(lambda _=False, aid=agent.id: self._select(aid))
            self._buttons[agent.id] = btn
            lay.addWidget(btn)
        lay.addStretch()
        if self._buttons:
            self._select("auto", emit=False)

    def _select(self, agent_id: str, *, emit: bool = True) -> None:
        for aid, btn in self._buttons.items():
            btn.setChecked(aid == agent_id)
        if emit:
            self.zone_selected.emit(agent_id)

    def set_zone(self, agent_id: str) -> None:
        if agent_id in self._buttons:
            self._select(agent_id)


class ConceptFluxPanel(QFrame):
    """Sections repliables — concept 5."""

    module_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("concept_flux_panel")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 4, 8, 4)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        host = QWidget()
        self._col = QVBoxLayout(host)
        self._col.setSpacing(8)
        for agent, specs in agent_nav_groups():
            box = QGroupBox(f"{agent.icon} {agent.label}")
            box.setCheckable(True)
            box.setChecked(agent.id in ("auto", "life"))
            row = QHBoxLayout(box)
            row.setSpacing(6)
            for spec in specs[:8]:
                row.addWidget(self._module_btn(spec))
            row.addStretch()
            self._col.addWidget(box)
        self._col.addStretch()
        scroll.setWidget(host)
        outer.addWidget(scroll)

    def _module_btn(self, spec: AppSpec) -> QPushButton:
        idx = panel_index(spec.app_id)
        btn = QPushButton(f"{spec.icon} {spec.title}")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        if idx >= 0:
            btn.clicked.connect(lambda _=False, i=idx: self.module_requested.emit(i))
        return btn


def apply_concept_to_shell(shell, slug: str) -> None:
    """Applique la disposition d'un concept au GaiaExpertShell."""
    if slug not in CONCEPT_SLUGS:
        slug = "rail-contextuel"

    accent = concept_accent(slug)
    shell._stage_host.setStyleSheet(
        f"QWidget#expert_stage_host {{ border-left: 3px solid {accent}; }}"
    )

    show_rail = slug in ("chat-first", "hub-tuiles", "onglets-recherche")
    show_chips = slug in ("rail-contextuel", "onglets-recherche")
    show_zone = slug == "rail-contextuel"
    show_search = slug in ("onglets-recherche", "flux-unique")
    show_flux = slug == "flux-unique"

    shell.agent_rail.setVisible(show_rail)
    shell.module_bar.setVisible(show_chips)
    shell._zone_rail.setVisible(show_zone)
    shell._search_bar.setVisible(show_search)
    shell._flux_panel.setVisible(show_flux)

    if slug == "hub-tuiles":
        shell.agent_rail.setFixedHeight(56)
        for agent in ui_agents():
            btn = shell.agent_rail._buttons.get(agent.id)
            if btn:
                btn.setStyleSheet(
                    agent_pill_qss(agent, selected=btn.isChecked())
                    + " QPushButton { min-width: 88px; padding: 8px 14px; font-size: 12px; }"
                )
    else:
        shell.agent_rail.setFixedHeight(40)

    shell._current_concept = slug
