"""Sidebar expert v3 — navigation par équipe d'agents (6 domaines)."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from apps.registry import AppSpec, panel_index
from core.agents.nav import agent_nav_groups, quick_pin_apps
from core.gaia_common import GAIA_VERSION
from ui.agent_tokens import agent_rail_style, color_for_agent
from ui.card_styles import chip_badge_style, shell_qss, sync_from_theme
from ui.controls import ModeSwitch
from ui.dpi import fluid_bounds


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


class NavGroupCard(QFrame):
    """Groupe repliable — couleur rail = agent."""

    def __init__(self, agent_id: str, title: str, specs: list[AppSpec], parent=None):
        super().__init__(parent)
        self.agent_id = agent_id
        self.setObjectName("nav_group")
        self._expanded = True

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._rail = QFrame()
        self._rail.setObjectName("nav_group_rail")
        self._rail.setFixedWidth(3)
        self._rail.setStyleSheet(agent_rail_style(agent_id))
        root.addWidget(self._rail)

        inner = QWidget()
        inner_lay = QVBoxLayout(inner)
        inner_lay.setContentsMargins(10, 8, 8, 8)
        inner_lay.setSpacing(4)

        self._head = QWidget()
        head = QHBoxLayout(self._head)
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(6)
        self._title = QLabel(title)
        self._title.setObjectName("nav_group_title")
        self._title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._title, 1)
        self._count = QLabel(str(len(specs)))
        self._count.setObjectName("nav_group_count")
        self._count.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._count)
        self._chevron = QPushButton("▾")
        self._chevron.setObjectName("nav_chevron")
        self._chevron.setFixedSize(22, 22)
        self._chevron.setToolTip("Replier ou déplier ce groupe de modules")
        self._chevron.clicked.connect(self._toggle)
        head.addWidget(self._chevron)
        self._head.mousePressEvent = self._on_head_click  # type: ignore[method-assign]
        inner_lay.addWidget(self._head)

        self._body = QWidget()
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(0, 4, 0, 0)
        self._body_layout.setSpacing(3)
        self._buttons: list[NavModuleButton] = []
        for spec in specs:
            idx = panel_index(spec.app_id)
            btn = NavModuleButton(spec, idx, agent_id, self._body)
            self._body_layout.addWidget(btn)
            self._buttons.append(btn)
        inner_lay.addWidget(self._body)
        root.addWidget(inner, 1)

    def buttons(self) -> list[NavModuleButton]:
        return self._buttons

    def _toggle(self) -> None:
        self._expanded = not self._expanded
        self._body.setVisible(self._expanded)
        self._chevron.setText("▾" if self._expanded else "▸")

    def _on_head_click(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle()


class ExpertSidebar(QFrame):
    """Colonne gauche v3 — équipe d'agents + accès rapide."""

    WIDTH = 284
    module_requested = pyqtSignal(int)
    mode_changed = pyqtSignal(str)
    theme_cycle_requested = pyqtSignal()

    def __init__(self, initial_mode: str, theme_name: str, parent=None):
        super().__init__(parent)
        self.setObjectName("expert_sidebar")
        min_w, max_w = fluid_bounds(self.WIDTH)
        self.setMinimumWidth(min_w)
        self.setMaximumWidth(max_w)
        self._nav_buttons: list[NavModuleButton] = []
        self._quick_buttons: list[NavQuickButton] = []
        self._group_cards: list[NavGroupCard] = []
        self._button_group = QButtonGroup(self)
        self._button_group.setExclusive(True)
        self._quick_group = QButtonGroup(self)
        self._quick_group.setExclusive(True)
        self._filter_text = ""
        self._build_ui(initial_mode, theme_name)

    def _build_ui(self, initial_mode: str, theme_name: str) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        brand_block = QFrame()
        brand_block.setObjectName("sidebar_brand")
        brand_lay = QVBoxLayout(brand_block)
        brand_lay.setContentsMargins(16, 16, 16, 12)
        brand_lay.setSpacing(4)

        row = QHBoxLayout()
        brand = QLabel("GAIA")
        brand.setObjectName("brand_title")
        row.addWidget(brand)
        row.addStretch()
        self.auto_badge = QLabel("AUTO · off")
        self.auto_badge.setObjectName("chip_badge")
        self.auto_badge.setStyleSheet(chip_badge_style())
        row.addWidget(self.auto_badge)
        brand_lay.addLayout(row)

        sub = QLabel("Ga-ia · compagnon local")
        sub.setObjectName("brand_sub")
        brand_lay.addWidget(sub)
        self.identity = QLabel(f"v{GAIA_VERSION} · 24 modules · 7 agents")
        self.identity.setObjectName("brand_tagline")
        brand_lay.addWidget(self.identity)
        outer.addWidget(brand_block)

        sep = QFrame()
        sep.setObjectName("accent_sep")
        outer.addWidget(sep)

        quick_wrap = QFrame()
        quick_wrap.setObjectName("sidebar_quick_zone")
        quick_outer = QVBoxLayout(quick_wrap)
        quick_outer.setContentsMargins(12, 10, 12, 8)
        quick_outer.setSpacing(6)
        qlbl = QLabel("ÉQUIPE — ACCÈS RAPIDE")
        qlbl.setObjectName("section_title")
        quick_outer.addWidget(qlbl)
        self._quick_row_widget = QWidget()
        self._quick_row_layout = QHBoxLayout(self._quick_row_widget)
        self._quick_row_layout.setContentsMargins(0, 0, 0, 0)
        self._quick_row_layout.setSpacing(6)
        quick_outer.addWidget(self._quick_row_widget)
        outer.addWidget(quick_wrap)

        ctrl = QFrame()
        ctrl.setObjectName("sidebar_controls")
        ctrl_lay = QVBoxLayout(ctrl)
        ctrl_lay.setContentsMargins(12, 8, 12, 10)
        ctrl_lay.setSpacing(8)
        self._mode_switch = ModeSwitch(initial_mode)
        self._mode_switch.setFixedWidth(self.WIDTH - 24)
        self._mode_switch.mode_changed.connect(self.mode_changed.emit)
        ctrl_lay.addWidget(self._mode_switch, 0, Qt.AlignmentFlag.AlignHCenter)
        theme_row = QHBoxLayout()
        theme_lbl = QLabel("Thème")
        theme_lbl.setObjectName("ctrl_label")
        theme_row.addWidget(theme_lbl)
        self.theme_btn = QPushButton(theme_name)
        self.theme_btn.setObjectName("theme_btn")
        self.theme_btn.setToolTip("Changer le thème de l'interface")
        self.theme_btn.clicked.connect(self.theme_cycle_requested.emit)
        theme_row.addWidget(self.theme_btn, 1)
        ctrl_lay.addLayout(theme_row)
        outer.addWidget(ctrl)

        search_wrap = QFrame()
        search_lay = QVBoxLayout(search_wrap)
        search_lay.setContentsMargins(12, 0, 12, 8)
        search_lay.setSpacing(4)
        nav_title_row = QHBoxLayout()
        nav_title = QLabel("MODULES PAR AGENT")
        nav_title.setObjectName("section_title")
        nav_title_row.addWidget(nav_title)
        nav_title_row.addStretch()
        search_lay.addLayout(nav_title_row)
        self._search = QLineEdit()
        self._search.setObjectName("nav_search")
        self._search.setPlaceholderText("Filtrer…")
        self._search.textChanged.connect(self._on_filter)
        search_lay.addWidget(self._search)
        outer.addWidget(search_wrap)

        scroll = QScrollArea()
        scroll.setObjectName("nav_scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        nav_body = QWidget()
        self._nav_layout = QVBoxLayout(nav_body)
        self._nav_layout.setContentsMargins(8, 0, 8, 8)
        self._nav_layout.setSpacing(8)
        self._rebuild_groups()
        self._nav_layout.addStretch()
        scroll.setWidget(nav_body)
        outer.addWidget(scroll, 1)

        foot = QFrame()
        foot.setObjectName("sidebar_footer")
        foot_lay = QHBoxLayout(foot)
        foot_lay.setContentsMargins(12, 8, 12, 12)
        self.cluster_chip = QLabel("● RJ45 …")
        self.cluster_chip.setObjectName("chip_badge")
        self.cluster_chip.setStyleSheet(chip_badge_style())
        foot_lay.addWidget(self.cluster_chip)
        foot_lay.addStretch()
        outer.addWidget(foot)

    def _rebuild_quick_pins(self) -> None:
        while self._quick_row_layout.count():
            item = self._quick_row_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._quick_buttons.clear()
        for _btn in self._quick_group.buttons():
            self._quick_group.removeButton(_btn)

        from apps.registry import get_app

        for app_id in quick_pin_apps():
            spec = get_app(app_id)
            if not spec:
                continue
            from core.agents import agent_for_app

            aid = agent_for_app(app_id).id
            idx = panel_index(app_id)
            btn = NavQuickButton(spec, idx, aid, self._quick_row_widget)
            self._quick_row_layout.addWidget(btn)
            self._quick_group.addButton(btn)
            btn.clicked.connect(lambda checked, i=idx: self.module_requested.emit(i))
            self._quick_buttons.append(btn)
        self._quick_row_layout.addStretch()

    def _rebuild_groups(self) -> None:
        while self._nav_layout.count():
            item = self._nav_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._nav_buttons.clear()
        self._group_cards.clear()
        for _btn in self._button_group.buttons():
            self._button_group.removeButton(_btn)

        for agent, specs in agent_nav_groups():
            title = f"{agent.icon} {agent.label}"
            card = NavGroupCard(agent.id, title, list(specs), self)
            self._group_cards.append(card)
            self._nav_layout.addWidget(card)
            for btn in card.buttons():
                self._button_group.addButton(btn)
                btn.clicked.connect(lambda checked, i=btn.panel_index: self.module_requested.emit(i))
                self._nav_buttons.append(btn)

        self._rebuild_quick_pins()
        self._apply_filter(self._filter_text)

    def _on_filter(self, text: str) -> None:
        self._filter_text = text.strip().lower()
        self._apply_filter(self._filter_text)

    def _apply_filter(self, needle: str) -> None:
        for card in self._group_cards:
            visible_any = False
            for btn in card.buttons():
                show = (
                    not needle
                    or needle in btn.text().lower()
                    or needle in btn.app_id.lower()
                    or needle in btn.agent_id.lower()
                )
                btn.setVisible(show)
                visible_any = visible_any or show
            card.setVisible(visible_any or not needle)

    def rebuild(self) -> None:
        self._rebuild_groups()

    def set_active_panel(self, panel_idx: int) -> None:
        for btn in self._nav_buttons:
            btn.setChecked(btn.panel_index == panel_idx)
        for btn in self._quick_buttons:
            btn.setChecked(btn.panel_index == panel_idx)

    def set_active_app(self, app_id: str) -> None:
        self.set_active_panel(panel_index(app_id))

    def sync_mode(self, mode: str) -> None:
        if hasattr(self, "_mode_switch"):
            self._mode_switch.sync_mode(mode)

    def set_theme_label(self, name: str) -> None:
        self.theme_btn.setText(name)

    def set_autopilot_badge(self, on: bool) -> None:
        if on:
            self.auto_badge.setText("AUTO · on")
            self.auto_badge.setStyleSheet(chip_badge_style(on=True))
        else:
            self.auto_badge.setText("AUTO · off")
            self.auto_badge.setStyleSheet(chip_badge_style())

    def set_cluster_status(self, text: str, level: str = "idle") -> None:
        self.cluster_chip.setText(f"● {text}")
        self.cluster_chip.setStyleSheet(chip_badge_style(level))

    def apply_theme(self, panel: str, line: str) -> None:
        sync_from_theme()
        self.setStyleSheet(shell_qss(panel, line, border_side="right"))

    @property
    def mode_switch(self) -> ModeSwitch:
        return self._mode_switch

    @property
    def nav_buttons(self) -> list[NavModuleButton]:
        return self._nav_buttons
