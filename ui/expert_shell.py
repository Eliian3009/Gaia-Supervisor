"""Shell expert v4 — même ergonomie que le mode novice + accès 24 modules."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLineEdit, QVBoxLayout, QWidget

from core.ui_concept import get_ui_concept, set_ui_concept
from ui.concept_layout import ConceptFluxPanel, ZoneSideRail, apply_concept_to_shell
from ui.live_creations import LiveCreations
from ui.shell_chrome import AgentRail, ModuleChipBar, ShellHeader
from ui.skin_selector import SkinSelector
from ui.status_column import StatusColumn


class GaiaExpertShell(QFrame):
    """Mode expert — chrome minimaliste, tiroirs latéraux, pile de modules."""

    WIDTH = 0  # pleine largeur — plus de sidebar fixe
    module_requested = pyqtSignal(int)
    mode_changed = pyqtSignal(str)
    theme_cycle_requested = pyqtSignal()
    agent_changed = pyqtSignal(str)
    concept_changed = pyqtSignal(str)
    search_requested = pyqtSignal(str)

    def __init__(self, initial_mode: str, theme_name: str, ping_fn=None, parent=None):
        super().__init__(parent)
        self.setObjectName("gaia_expert_shell")
        self._chrome_visible = True
        self._drawer_width = 320
        self._ping_fn = ping_fn
        self._current_concept = get_ui_concept()
        self._applying_concept = False

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._chrome = QWidget()
        chrome_lay = QVBoxLayout(self._chrome)
        chrome_lay.setContentsMargins(0, 0, 0, 0)
        chrome_lay.setSpacing(0)

        self.header = ShellHeader(initial_mode, theme_name, expert=True)
        self.header.mode_changed.connect(self.mode_changed.emit)
        self.header.theme_cycle_requested.connect(self.theme_cycle_requested.emit)
        self.header.drawer_toggled.connect(self._on_drawer_toggle)
        chrome_lay.addWidget(self.header)

        self.skin_selector = SkinSelector()
        self.skin_selector.skin_changed.connect(self.apply_ui_concept)
        chrome_lay.addWidget(self.skin_selector)

        self._search_bar = QLineEdit()
        self._search_bar.setObjectName("concept_search")
        self._search_bar.setPlaceholderText("Rechercher un module… (Entrée)")
        self._search_bar.setClearButtonEnabled(True)
        self._search_bar.returnPressed.connect(self._on_search)
        self._search_bar.hide()
        chrome_lay.addWidget(self._search_bar)

        self.agent_rail = AgentRail()
        self.agent_rail.agent_selected.connect(self._on_agent_selected)
        chrome_lay.addWidget(self.agent_rail)

        self.module_bar = ModuleChipBar()
        self.module_bar.module_requested.connect(self.module_requested.emit)
        chrome_lay.addWidget(self.module_bar)

        self._flux_panel = ConceptFluxPanel()
        self._flux_panel.module_requested.connect(self.module_requested.emit)
        self._flux_panel.hide()
        chrome_lay.addWidget(self._flux_panel)

        self.header.agent_combo.currentIndexChanged.connect(self._on_combo_agent)

        root.addWidget(self._chrome)

        self._body = QHBoxLayout()
        self._body.setContentsMargins(0, 0, 0, 0)
        self._body.setSpacing(0)

        self._zone_rail = ZoneSideRail()
        self._zone_rail.zone_selected.connect(self._on_zone_rail_selected)
        self._zone_rail.hide()
        self._body.addWidget(self._zone_rail)

        self._stage_host = QWidget()
        self._stage_host.setObjectName("expert_stage_host")
        stage_lay = QVBoxLayout(self._stage_host)
        stage_lay.setContentsMargins(0, 0, 0, 0)
        self._body.addWidget(self._stage_host, 1)

        self.status_column = StatusColumn(ping_fn=ping_fn)
        self.status_column.setVisible(False)
        self.status_column.setFixedWidth(0)
        self._body.addWidget(self.status_column)

        self.live_creations = LiveCreations()
        self.live_creations.setVisible(False)
        self.live_creations.setFixedWidth(0)
        self._body.addWidget(self.live_creations)

        body_w = QWidget()
        body_w.setLayout(self._body)
        root.addWidget(body_w, 1)

        # Compat gaia_opal / tests
        self.mode_switch = self.header.mode_switch
        self.theme_btn = getattr(self.header, "theme_btn", None)
        self.auto_badge = None
        self.nav_buttons: list = []
        self.cluster_chip = None

        self.apply_ui_concept(self._current_concept, persist=False)
        self.skin_selector.select_skin(self._current_concept)

    def apply_ui_concept(self, slug: str, *, persist: bool = True) -> None:
        """Applique un des 5 concepts UI unifiée."""
        if self._applying_concept:
            return
        self._applying_concept = True
        try:
            if persist:
                slug = set_ui_concept(slug)
            self._current_concept = slug
            apply_concept_to_shell(self, slug)
            self.skin_selector.apply_skin(slug, self._stage_host)
            if slug == "chat-first":
                idx = self.module_bar.primary_module_index()
                if idx is None or idx < 0:
                    from apps.registry import panel_index

                    hub = panel_index("gaia_hub")
                    if hub >= 0:
                        self.module_requested.emit(hub)
            self.concept_changed.emit(slug)
        finally:
            self._applying_concept = False

    def _on_zone_rail_selected(self, agent_id: str) -> None:
        self.module_bar.set_agent(agent_id)
        self._sync_agent_combo(agent_id)
        self.agent_changed.emit(agent_id)
        self._open_primary_module(agent_id)

    def _on_search(self) -> None:
        query = self._search_bar.text().strip()
        if query:
            self.search_requested.emit(query)

    def mount_stage(self, widget: QWidget) -> None:
        """Intègre CenterStage (ou pile de panneaux) dans le corps."""
        lay = self._stage_host.layout()
        while lay.count():
            item = lay.takeAt(0)
            w = item.widget()
            if w and w is not widget:
                w.setParent(None)
        if widget.parent() is not self._stage_host:
            lay.addWidget(widget)

    def set_chrome_visible(self, visible: bool) -> None:
        self._chrome_visible = visible
        self._chrome.setVisible(visible)

    def set_active_panel(self, panel_idx: int) -> None:
        from apps.registry import panel_order

        ids = panel_order()
        if panel_idx < 0 or panel_idx >= len(ids):
            return
        app_id = ids[panel_idx]
        self.module_bar.set_active_app(app_id)
        try:
            from core.agents import agent_for_app

            agent_id = agent_for_app(app_id).id
            self.agent_rail.set_agent(agent_id, navigate=False)
            self.module_bar.set_agent(agent_id)
            self._sync_agent_combo(agent_id)
        except Exception:
            pass

    def set_active_app(self, app_id: str) -> None:
        from apps.registry import panel_index

        self.set_active_panel(panel_index(app_id))

    def set_theme_label(self, name: str) -> None:
        self.header.set_theme_label(name)

    def sync_mode(self, mode: str) -> None:
        self.header.sync_mode(mode)

    def set_autopilot_badge(self, on: bool) -> None:
        pass  # toggle dans header géré par gaia_opal

    def set_cluster_status(self, text: str, level: str = "idle") -> None:
        pass

    def rebuild(self) -> None:
        aid = "auto"
        for a_id, btn in self.agent_rail._buttons.items():
            if btn.isChecked():
                aid = a_id
                break
        self.module_bar.set_agent(aid)

    def apply_theme(self, panel: str, line: str) -> None:
        from ui.minimal_qss import minimal_shell_qss
        from ui.themes import get_t

        self.setStyleSheet(minimal_shell_qss(get_t()))
        if hasattr(self.status_column, "apply_theme"):
            self.status_column.apply_theme(panel, line)

    def stop_timers(self) -> None:
        if hasattr(self.status_column, "stop_timers"):
            self.status_column.stop_timers()

    def show_preview(self, text: str) -> None:
        if hasattr(self.status_column, "show_preview"):
            self.status_column.show_preview(text)

    def _on_agent_selected(self, agent_id: str) -> None:
        self.module_bar.set_agent(agent_id)
        self._sync_agent_combo(agent_id)
        self.agent_changed.emit(agent_id)
        self._open_primary_module(agent_id)

    def _on_combo_agent(self, _index: int) -> None:
        agent_id = self.header.agent_combo.currentData()
        if agent_id:
            self.agent_rail.set_agent(str(agent_id))

    def _sync_agent_combo(self, agent_id: str) -> None:
        for i in range(self.header.agent_combo.count()):
            if self.header.agent_combo.itemData(i) == agent_id:
                self.header.agent_combo.blockSignals(True)
                self.header.agent_combo.setCurrentIndex(i)
                self.header.agent_combo.blockSignals(False)
                break

    def _open_primary_module(self, agent_id: str) -> None:
        if not agent_id:
            return
        if agent_id == "auto":
            from apps.registry import panel_index

            idx = panel_index("gaia_hub")
            if idx >= 0:
                self.module_requested.emit(idx)
            return
        idx = self.module_bar.primary_module_index()
        if idx is not None and idx >= 0:
            self.module_requested.emit(idx)

    def _on_drawer_toggle(self, key: str, on: bool) -> None:
        mapping = {
            "status": self.status_column,
            "creations": self.live_creations,
        }
        widget = mapping.get(key)
        if widget is None:
            return
        # Un seul tiroir ouvert à droite (sauf média géré ailleurs)
        if on:
            for k, w in mapping.items():
                if k != key:
                    w.setVisible(False)
                    w.setFixedWidth(0)
                    btn = getattr(self.header, f"btn_{k}", None)
                    if btn:
                        btn.setChecked(False)
        if on:
            widget.setVisible(True)
            widget.setFixedWidth(self._drawer_width)
            if key == "status" and hasattr(widget, "refresh_stats"):
                widget.refresh_stats()
        else:
            widget.setFixedWidth(0)
            widget.setVisible(False)

    def _close_drawer(self, key: str) -> None:
        btn = getattr(self.header, f"btn_{key}", None)
        if btn:
            btn.setChecked(False)
        self._on_drawer_toggle(key, False)
