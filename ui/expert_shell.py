"""Shell expert v4 — même ergonomie que le mode novice + accès 24 modules."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QWidget

from core.ui_mode import MODE_EXPERT
from ui.insight_mount import ensure_insight_visible
from ui.insight_rail import InsightRail
from ui.live_creations import LiveCreations
from ui.shell_chrome import AgentRail, ChromeStack, ModuleChipBar, ShellHeader
from ui.nav_two_tier import NavTwoTier
from apps.registry import panel_index
from core.interaction_observer import nav_sub_tab
from ui.skin_layouts import apply_skin_layout
from ui.skin_selector import SkinSelector
from ui.status_column import StatusColumn


class GaiaExpertShell(QFrame):
    """Mode expert — chrome minimaliste, tiroirs latéraux, pile de modules."""

    WIDTH = 0  # pleine largeur — plus de sidebar fixe
    module_requested = pyqtSignal(int)
    mode_changed = pyqtSignal(str)
    surface_mode_changed = pyqtSignal(str)
    skin_changed = pyqtSignal(str)
    theme_cycle_requested = pyqtSignal()
    agent_changed = pyqtSignal(str)

    def __init__(self, initial_mode: str, theme_name: str, ping_fn=None, parent=None):
        super().__init__(parent)
        self.setObjectName("gaia_expert_shell")
        self._chrome_visible = True
        self._drawer_width = 320
        self._ping_fn = ping_fn

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._chrome = ChromeStack()
        chrome_lay = QVBoxLayout(self._chrome)
        chrome_lay.setContentsMargins(0, 0, 0, 0)
        chrome_lay.setSpacing(0)

        self.header = ShellHeader(initial_mode, theme_name, expert=True)
        self.header.mode_changed.connect(self.mode_changed.emit)
        self.header.theme_cycle_requested.connect(self.theme_cycle_requested.emit)
        self.header.drawer_toggled.connect(self._on_drawer_toggle)
        chrome_lay.addWidget(self.header)

        # Navigation principale a 2 niveaux (refonte Ga-ia : Ligne1 fixe + Ligne2 contextuelle)
        self.nav_two_tier = NavTwoTier(initial_main="Ga-ia")
        self.nav_two_tier.sub_tab_selected.connect(self._on_nav_sub_tab)
        self.nav_two_tier.auto_toggled.connect(self._on_nav_auto)
        chrome_lay.addWidget(self.nav_two_tier)

        # AgentRail / ModuleChipBar : conserves comme attributs (compat gaia_opal)
        # mais RETIRES du layout — NavTwoTier est desormais l'unique navigation.
        # Cela elimine les widgets morts empiles dans le chrome.
        self.agent_rail = AgentRail()
        self.agent_rail.agent_selected.connect(self._on_agent_selected)
        self.agent_rail.hide()
        self.module_bar = ModuleChipBar()
        self.module_bar.module_requested.connect(self.module_requested.emit)
        self.module_bar.hide()

        self.skin_selector = SkinSelector()
        self.skin_selector.skin_changed.connect(self._on_skin_changed)
        chrome_lay.addWidget(self.skin_selector)

        self.header.agent_combo.currentIndexChanged.connect(self._on_combo_agent)

        root.addWidget(self._chrome)

        self._body = QHBoxLayout()
        self._body.setContentsMargins(0, 0, 0, 0)
        self._body.setSpacing(0)
        # Stage multi-surface (chat/monitor/operate/compose) — refonte Ga-ia
        from ui.surface_views import SurfaceStack
        self.surface_stack = SurfaceStack()
        # Alias de compat : la vue chat du stack joue le role d'expert_stage_host
        # (code existant + tests y reference _stage_host).
        self._stage_host = self.surface_stack.view("chat")
        self._body.addWidget(self.surface_stack, 1)

        # Refonte Ga-ia : la barre de modes de surface (header) pilote le stack
        self.header.surface_mode_changed.connect(self.surface_stack.set_mode)
        self.header.surface_mode_changed.connect(self.surface_mode_changed.emit)

        # StatusColumn / LiveCreations : conserves comme attributs (compat
        # gaia_opal + tiroirs) mais RETIRES du layout — ils ne sont affiches
        # QUE via _on_drawer_toggle (tiroir), pas empiles en permanence.
        self.status_column = StatusColumn(ping_fn=ping_fn)
        self.status_column.setVisible(False)
        self.status_column.setFixedWidth(0)
        self.live_creations = LiveCreations()
        self.live_creations.setVisible(False)
        self.live_creations.setFixedWidth(0)

        self.insight_rail = InsightRail()
        ensure_insight_visible(self.insight_rail)
        self._body.addWidget(self.insight_rail)

        body_w = QWidget()
        body_w.setLayout(self._body)
        root.addWidget(body_w, 1)

        # Compat gaia_opal / tests
        self.mode_switch = self.header.mode_switch
        self.theme_btn = getattr(self.header, "theme_btn", None)
        self.auto_badge = None
        self.nav_buttons: list = []
        self.cluster_chip = None

    def mount_stage(self, widget: QWidget) -> None:
        """Intègre CenterStage (ou pile de panneaux) dans la vue Chat du stack."""
        chat_view = self.surface_stack.view("chat")
        lay = chat_view.layout() if chat_view.layout() else QVBoxLayout(chat_view)
        while lay.count():
            item = lay.takeAt(0)
            w = item.widget()
            if w and w is not widget:
                w.setParent(None)
        if widget.parent() is not chat_view:
            lay.addWidget(widget)

    def set_chrome_visible(self, visible: bool) -> None:
        self._chrome_visible = visible
        self._chrome.setVisible(visible)
        ensure_insight_visible(getattr(self, "insight_rail", None))
        if hasattr(self, "insight_rail"):
            self.insight_rail.refresh_all()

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
        from ui.ambient_paint import ambient_stage_qss
        from ui.minimal_qss import minimal_shell_qss
        from ui.themes import get_t

        t = get_t()
        self.setStyleSheet(ambient_stage_qss(t) + minimal_shell_qss(t))
        if hasattr(self, "skin_selector"):
            self.skin_selector.refresh_theme()
        if hasattr(self.status_column, "apply_theme"):
            self.status_column.apply_theme(panel, line)
        if hasattr(self, "insight_rail") and hasattr(self.insight_rail, "apply_theme"):
            self.insight_rail.apply_theme(panel, line)

    def stop_timers(self) -> None:
        if hasattr(self.status_column, "stop_timers"):
            self.status_column.stop_timers()
        if hasattr(self, "insight_rail") and hasattr(self.insight_rail, "stop_timers"):
            self.insight_rail.stop_timers()

    def show_preview(self, text: str) -> None:
        if hasattr(self.status_column, "show_preview"):
            self.status_column.show_preview(text)

    def apply_skin(self, slug: str) -> None:
        self.skin_selector.select_skin(slug, emit=False)
        apply_skin_layout(self, slug)
        if hasattr(self, "insight_rail"):
            self.insight_rail.refresh_all()

    def _on_skin_changed(self, slug: str) -> None:
        apply_skin_layout(self, slug)
        self.skin_changed.emit(slug)

    def _on_agent_selected(self, agent_id: str) -> None:
        self.module_bar.set_agent(agent_id)
        self._sync_agent_combo(agent_id)
        self.agent_changed.emit(agent_id)
        self._open_primary_module(agent_id)

    # --- Navigation 2 niveaux (refonte Ga-ia) ---
    def _on_nav_sub_tab(self, app_id: str, detail=None) -> None:
        main_tab = getattr(self.nav_two_tier, "_main", "?")
        sub_label = "?"
        try:
            for lbl, aid, _d in self.nav_two_tier._SUBTABS.get(main_tab, []):
                if aid == app_id and _d == detail:
                    sub_label = lbl; break
        except Exception:
            pass
        nav_sub_tab(main_tab, sub_label, app_id, detail)
        idx = panel_index(app_id)
        if idx < 0:
            from core.defect_log import log_defect
            log_defect("nav2 sub_tab", ValueError(f"app_id inconnu: {app_id}"))
            return
        self.module_requested.emit(idx)
        # transmet le detail (sous-section du hub) au panneau cible si supporte
        if detail:
            try:
                panel = self._stage_host.layout().itemAt(0).widget() \
                    if self._stage_host.layout().count() else None
                if panel is not None and hasattr(panel, "set_sub_tab"):
                    panel.set_sub_tab(detail)
            except Exception:
                pass

    def _on_nav_auto(self, on: bool) -> None:
        self.header.auto_toggle.setChecked(on) if hasattr(self.header, "auto_toggle") else None
        # bascule mode auto de l'agent (reutilise la logique agent 'auto')
        self._open_primary_module("auto" if on else "")
        self.agent_changed.emit("auto" if on else "")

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
            "media": self._media if hasattr(self, "_media") else None,
            "status": self.status_column,
            "creations": self.live_creations,
        }
        widget = mapping.get(key)
        if widget is None:
            return
        # Un seul tiroir ouvert à droite (sauf média géré ailleurs)
        if on:
            for k, w in mapping.items():
                if k != key and w is not None:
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
        ensure_insight_visible(getattr(self, "insight_rail", None))

    def _close_drawer(self, key: str) -> None:
        btn = getattr(self.header, f"btn_{key}", None)
        if btn:
            btn.setChecked(False)
        self._on_drawer_toggle(key, False)
