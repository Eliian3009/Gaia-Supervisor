"""Composants chrome partagés — mode simple et expert."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from apps.registry import AppSpec, panel_index
from core.agents import ui_agents
from core.agents.nav import agent_nav_groups
from core.gaia_common import GAIA_VERSION
from ui.agent_tokens import color_for_agent
from ui.amber_glass_pill import AmberGlassIconButton, AmberGlassPillButton
from ui.controls import ModeSwitch, ToggleSwitch
from ui.pill_metrics import (
    CHROME_HEADER_H,
    CHROME_ROW_MARGINS,
    CHROME_SKIN_ROW_H,
    ICON_BTN_RELIEF,
    ICON_BTN_SIZE,
    TAB_RELIEF,
    TAB_ROW_HEIGHT,
    TAB_SPACING,
    apply_row_layout,
)
from ui.ui_typography import chrome_font
from ui.connection_status_bar import ConnectionStatusBar
from ui.surface_mode_bar import SurfaceModeBar


class ShellHeader(QFrame):
    """En-tête unifié Ga-ia — combo, tiroirs, autopilot, mode."""

    theme_cycle_requested = pyqtSignal()
    mode_changed = pyqtSignal(str)
    surface_mode_changed = pyqtSignal(str)
    drawer_toggled = pyqtSignal(str, bool)
    connection_requested = pyqtSignal(str)  # relay de conn_bar : "wifi"|"bluetooth"|"usb"

    def __init__(self, initial_mode: str, theme_name: str, *, expert: bool = True, parent=None):
        super().__init__(parent)
        self.setObjectName("minimal_header")
        self._expert = expert
        root = QVBoxLayout(self)
        root.setContentsMargins(*CHROME_ROW_MARGINS)
        root.setSpacing(2)
        lay = QHBoxLayout()
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(TAB_SPACING)
        root.addLayout(lay, 0)

        brand = QLabel("Ga-ia")
        brand.setObjectName("minimal_brand")
        brand.setFont(chrome_font(16, weight=QFont.Weight.DemiBold))
        lay.addWidget(brand)

        self.agent_combo = QComboBox()
        self.agent_combo.setObjectName("agent_combo")
        self.agent_combo.setMinimumWidth(130)
        for agent in ui_agents():
            label = f"{agent.icon}  {agent.label}"
            if agent.id == "auto":
                label += "  (auto)"
            self.agent_combo.addItem(label, agent.id)
        lay.addWidget(self.agent_combo)
        if expert:
            self.agent_combo.hide()

        lay.addStretch(1)

        for key, icon, tip in (
            ("media", "📷", "Caméra et micro"),
            ("status", "⚡", "État système"),
            ("creations", "🎨", "Galerie créations"),
        ):
            if expert:
                continue
            if not expert and key in ("status", "creations"):
                continue
            btn = AmberGlassIconButton(icon, size=ICON_BTN_SIZE, radius=10, relief=ICON_BTN_RELIEF)
            btn.setObjectName("header_tool_btn")
            btn.setToolTip(tip)
            btn.clicked.connect(lambda checked, k=key: self.drawer_toggled.emit(k, checked))
            setattr(self, f"btn_{key}", btn)
            lay.addWidget(btn)

        if expert:
            theme_btn = AmberGlassPillButton(theme_name[:9], radius=12, relief=TAB_RELIEF)
            theme_btn.setCheckable(False)
            theme_btn.setObjectName("theme_btn")
            theme_btn.setToolTip("Changer de thème")
            theme_btn.clicked.connect(self.theme_cycle_requested.emit)
            self.theme_btn = theme_btn
            lay.addWidget(theme_btn)

        auto_lbl = QLabel("Auto")
        auto_lbl.setObjectName("minimal_muted")
        auto_lbl.setFont(chrome_font(9))
        lay.addWidget(auto_lbl)
        self.auto_toggle = ToggleSwitch(False)
        lay.addWidget(self.auto_toggle)

        self.mode_switch = ModeSwitch(initial_mode)
        self.mode_switch.mode_changed.connect(self.mode_changed.emit)
        lay.addWidget(self.mode_switch)

        # Barre de modes de surface (chat/monitor/operate/compose) — refonte Ga-ia
        self.surface_mode_bar = SurfaceModeBar("chat")
        self.surface_mode_bar.setObjectName("surface_mode_bar")
        self.surface_mode_bar.surface_mode_changed.connect(self.surface_mode_changed.emit)
        lay.addWidget(self.surface_mode_bar)

        ver = QLabel(f"v{GAIA_VERSION.split('-')[0]}")
        ver.setObjectName("minimal_muted")
        ver.setFont(chrome_font(8))
        ver.setToolTip(f"v{GAIA_VERSION}")
        lay.addWidget(ver)

        # Rangée 2 : pastilles live Wi-Fi / Bluetooth / USB (sous le logo Ga-ia)
        self.conn_bar = ConnectionStatusBar()
        root.addWidget(self.conn_bar, 0)
        self.conn_bar.start()
        self.conn_bar.connection_requested.connect(self.connection_requested.emit)

    def set_theme_label(self, name: str) -> None:
        if hasattr(self, "theme_btn"):
            self.theme_btn.setText(name[:9])

    def sync_mode(self, mode: str) -> None:
        self.mode_switch.sync_mode(mode)


class AgentRail(QFrame):
    """Rail horizontal des agents."""

    agent_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("minimal_agent_rail")
        self._buttons: dict[str, AmberGlassPillButton] = {}
        lay = QHBoxLayout(self)
        apply_row_layout(self)
        for agent in ui_agents():
            c = color_for_agent(agent.id)
            pill = AmberGlassPillButton(f"{agent.icon} {agent.label}", c, relief=TAB_RELIEF)
            pill.setObjectName(f"agent_pill_{agent.id}")
            pill.clicked.connect(lambda _, aid=agent.id: self._select(aid))
            self._buttons[agent.id] = pill
            lay.addWidget(pill)
        lay.addStretch()
        self._select("auto")

    def _select(self, agent_id: str, *, emit: bool = True) -> None:
        for aid, pill in self._buttons.items():
            pill.setChecked(aid == agent_id)
        if emit:
            self.agent_selected.emit(agent_id)

    def set_agent(self, agent_id: str, *, navigate: bool = True) -> None:
        if agent_id in self._buttons:
            self._select(agent_id, emit=navigate)


class ModuleChipBar(QFrame):
    """Chips modules — filtrés par agent sélectionné."""

    module_requested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("module_chip_bar")
        self._agent_id = "auto"
        self._chip_group: list[AmberGlassPillButton] = []

        outer = QHBoxLayout(self)
        apply_row_layout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self._scroll = QScrollArea()
        self._scroll.setObjectName("suggestion_scroll")
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet("background: transparent; border: none;")
        self._host = QWidget()
        self._host.setStyleSheet("background: transparent;")
        self._row = QHBoxLayout(self._host)
        self._row.setContentsMargins(*CHROME_ROW_MARGINS)
        self._row.setSpacing(TAB_SPACING)
        self._scroll.setWidget(self._host)
        outer.addWidget(self._scroll)
        self._rebuild()

    def set_agent(self, agent_id: str) -> None:
        self._agent_id = agent_id
        self._rebuild()

    def set_active_app(self, app_id: str) -> None:
        for btn in self._chip_group:
            btn.setChecked(btn.property("app_id") == app_id)

    def primary_module_index(self) -> int | None:
        if self._agent_id == "auto" or not self._chip_group:
            return None
        app_id = self._chip_group[0].property("app_id")
        if not app_id:
            return None
        idx = panel_index(str(app_id))
        return idx if idx >= 0 else None

    def _rebuild(self) -> None:
        while self._row.count():
            item = self._row.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._chip_group.clear()

        specs: list[AppSpec] = []
        if self._agent_id == "auto":
            for agent, group in agent_nav_groups():
                if agent.id == "auto":
                    specs = list(group)
                    break
        else:
            for agent, group in agent_nav_groups():
                if agent.id == self._agent_id:
                    specs = list(group)
                    break

        for spec in specs:
            idx = panel_index(spec.app_id)
            if idx < 0:
                continue
            agent_id = self._agent_id if self._agent_id != "auto" else ""
            for agent, group in agent_nav_groups():
                if any(s.app_id == spec.app_id for s in group):
                    agent_id = agent.id
                    break
            c = color_for_agent(agent_id or "auto")
            chip = AmberGlassPillButton(f"{spec.icon} {spec.title}", c, relief=TAB_RELIEF)
            chip.setObjectName("module_chip")
            chip.setProperty("app_id", spec.app_id)
            chip.clicked.connect(lambda _, i=idx: self.module_requested.emit(i))
            self._row.addWidget(chip)
            self._chip_group.append(chip)
        self._row.addStretch()


class ChromeStack(QWidget):
    """Conteneur chrome unique — un seul fond, séparateurs légers."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("gaia_chrome_stack")

    def paintEvent(self, event) -> None:
        from PyQt6.QtCore import QRectF
        from PyQt6.QtGui import QPainter

        from ui.amber_glass import paint_chrome_stack, paint_row_separator

        painter = QPainter(self)
        stack_rect = QRectF(self.rect())
        paint_chrome_stack(painter, stack_rect)
        children = [self.layout().itemAt(i).widget() for i in range(self.layout().count())]
        children = [c for c in children if c and c.isVisible()]
        for child in children[:-1]:
            paint_row_separator(painter, QRectF(child.geometry()))
        painter.end()
        super().paintEvent(event)
