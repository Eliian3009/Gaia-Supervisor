"""Gaia-Opal — Interface desktop native pour Gaia-OS.
Layout expert v4 : shell type novice (header + agents + chips) + tiroirs [BOLT][ART].
Mode simple : GaiaMinimalShell (chat + rail agents + tiroirs savoir/média).
Thème défaut Orange Rouille · PyQt6 · offline · Trust=0.
"""
import bootstrap  # premier import — sys.path repo/core/modules, kernel/ hors path
import sys, os, json, time
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame, QListWidget,
    QListWidgetItem, QSplitter, QSizePolicy, QMenu, QSystemTrayIcon,
    QMessageBox, QLineEdit
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import (
    QIcon, QFont, QPalette, QColor, QPainter, QPixmap, QAction,
    QKeySequence, QShortcut
)
from apps.registry import (
    AppSpec,
    build_panel,
    dynamic_apps,
    expert_nav_groups,
    get_app,
    list_apps,
    panel_index,
    panel_order,
    register_app,
    set_panel_order,
    unregister_app,
)
from core.ui_mode import MODE_EXPERT, MODE_NOVICE, get_ui_mode, set_ui_mode
from core.gaia_common import GAIA_BASE, GAIA_VERSION, cfg
from core.logger import setup_logging, get_logger
# V39 — anti-crash UI : hooks globaux + helpers (import sûrs, PyQt6 paresseux)
from core.exceptions import install as install_anti_crash
from core.exceptions import report_exception, run_async, safe_reload
# V-DEFECT — journal des defauts UI/runtime pendant l'usage (correction iterative)
from core.defect_log import install_defect_hook, log_defect
from core.interaction_observer import (
    boot_stage, panel_switch, nav_sub_tab, tool_call, defect, summarize,
)
install_defect_hook()
from ui.expert_shell import GaiaExpertShell
from ui.themes import (
    THEMES,
    THEME_NAMES,
    THEME_DEFAULT,
    apply_theme_opal,
    get_t,
    set_theme,
    resolve_boot_theme,
    persist_ui_theme,
    boot_theme_fingerprint,
)
from ui.theme import access_qss, set_font_zoom  # V37 — zoom police + focus AA
from ui.qss_qt import sanitize_qt_qss

try:
    from kernel.node import portable_ping
except ImportError:
    import platform
    import subprocess

    def portable_ping(ip: str, timeout: float = 2.0) -> bool:
        system = platform.system().lower()
        try:
            if system == "windows":
                cmd = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), ip]
            else:
                cmd = ["ping", "-c", "1", "-W", str(max(1, int(timeout))), ip]
            result = subprocess.run(
                cmd, capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=timeout + 1,
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False

HERE = Path(__file__).resolve().parent

# Thèmes : source unique ui/themes.py (THEMES, THEME_DEFAULT importés ci-dessus)


def current_theme():
    """Retourne le nom du thème actif."""
    try:
        from ui.themes import _current_theme_name

        return _current_theme_name
    except Exception:
        return THEME_DEFAULT


# Compat : get_t réexporté depuis ui.themes


# ====================================================================
# 2) WIDGETS DE BASE
# ====================================================================
class SidebarButton(QPushButton):
    """Bouton de navigation dans la sidebar."""
    def __init__(self, icon_text, label, parent=None):
        super().__init__(parent)
        self._icon_text = icon_text
        self.setText(f"{icon_text}  {label}")
        self.setObjectName("nav")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

class ClusterIndicator(QWidget):
    """Indicateur de statut des 2 nœuds RJ45 du cluster."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(24)
        pc_ip, mini_ip = self._node_ips()
        self._nodes = {
            "PC":      {"ip": pc_ip, "status": "unknown"},
            "Mini-PC": {"ip": mini_ip, "status": "unknown"},
        }
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(5000)
        # Premier poll immédiat (évite 5s de points gris)
        QTimer.singleShot(0, self._poll)

    def _poll(self):
        """Vérifie la connectivité RJ45 PC <-> Mini-PC (IPs depuis gc.cfg)."""
        try:
            pc_ip, mini_ip = self._node_ips()
            self._nodes["PC"]["ip"] = pc_ip
            self._nodes["Mini-PC"]["ip"] = mini_ip
            self._nodes["PC"]["status"] = "online"  # nœud local : toujours présent
            self._nodes["Mini-PC"]["status"] = (
                "online" if portable_ping(mini_ip, timeout=0.5) else "offline"
            )
            self.update()
        except Exception as exc:  # V39 — un poll réseau ne tue jamais l'UI
            report_exception(exc, contexte="poll cluster RJ45")

    @staticmethod
    def _node_ips() -> tuple:
        """IPs des nœuds depuis la config (gaia.json) — défauts RJ45 si absentes."""
        try:
            return (
                str(cfg("node_pc_ip", "10.0.0.1")),
                str(cfg("node_minipc_ip", "10.0.0.2")),
            )
        except Exception:
            return "10.0.0.1", "10.0.0.2"

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = current_theme()
        theme = THEMES.get(t, THEMES[THEME_DEFAULT])
        x = 2
        for name, info in self._nodes.items():
            status = info["status"]
            color = (QColor(theme["green"]) if status == "online"
                     else QColor(theme["red"]) if status == "offline"
                     else QColor(theme["muted"]))
            p.setBrush(color)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(x, 6, 10, 10)
            p.setPen(QColor(theme["muted"]))
            p.setFont(QFont("Segoe UI", 7))
            p.drawText(x - 2, 20, 14, 10, Qt.AlignmentFlag.AlignCenter, name[:3])
            x += 55
        p.end()

class PreviewPane(QFrame):
    """Panneau de prévisualisation droite (optionnel)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("preview")
        self.setMinimumWidth(180)
        self.setMaximumWidth(380)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        self._header = QLabel("[SEARCH] Preview")
        self._header.setObjectName("muted")
        layout.addWidget(self._header)
        self._content = QLabel("Sélectionne un élément\npour l'apercevoir")
        self._content.setObjectName("muted")
        self._content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._content, 1)
        self.setVisible(True)

    def show_content(self, text, kind="text"):
        if kind and kind != "text":
            self._header.setText(f"[SEARCH] {kind}")
        self._content.setText(text)
        self.setVisible(True)

# ====================================================================
# 3) PANNEAUX MODULES
# ====================================================================
class PlaceholderPanel(QFrame):
    """Panneau temporaire pour un module pas encore intégré."""
    def __init__(self, title, icon, description, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon = QLabel(icon)
        self._icon.setObjectName("title")
        self._icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon.setStyleSheet("font-size: 48px;")
        self._title = QLabel(title)
        self._title.setObjectName("title")
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._desc = QLabel(description)
        self._desc.setObjectName("muted")
        self._desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._desc.setWordWrap(True)
        layout.addWidget(self._icon)
        layout.addWidget(self._title)
        layout.addWidget(self._desc)

class PanelSlot(QFrame):
    """Emplacement paresseux (V33) — remplacé par le vrai panneau à la 1re ouverture.

    Le lazy-load garantit qu'aucun module n'est importé/construit au boot :
    build_panel n'est appelé que dans _build_panel_at(), déclenché par
    _switch_panel() (premier affichage du panneau).
    """
    def __init__(self, icon, title, parent=None):
        super().__init__(parent)
        self.setObjectName("panel_slot")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon = QLabel(icon)
        self._icon.setObjectName("title")
        self._icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon.setStyleSheet("font-size: 42px;")
        self._title = QLabel(title)
        self._title.setObjectName("muted")
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._icon)
        layout.addWidget(self._title)

# ====================================================================
# 4) FENÊTRE PRINCIPALE
# ====================================================================
class GaiaOpalWindow(QMainWindow):
    mode_changed = pyqtSignal(str)

    def __init__(self, app, kernel_status=None):
        super().__init__()
        self._app = app
        self._kernel_status = dict(kernel_status or {})
        self.setWindowTitle(f"Gaia-Opal · {GAIA_VERSION}")
        try:
            self.setWindowFlag(Qt.WindowType.Window, True)
            self.setWindowFlag(Qt.WindowType.SplashScreen, False)
            self.setWindowFlag(Qt.WindowType.Tool, False)
        except Exception:
            pass
        self.setMinimumSize(900, 600)
        self.resize(1100, 720)
        boot_stage("window_created")

        # Widget central — colonne : [bannière kernel] + [sidebar | splitter]
        central = QWidget()
        central.setObjectName("gaia_canvas")
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self._kernel_banner = self._build_kernel_banner()
        outer.addWidget(self._kernel_banner)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        outer.addLayout(main_layout, 1)

        # === SHELL EXPERT (chrome type novice + 24 modules) ===
        boot_theme = resolve_boot_theme()
        self.expert_shell = GaiaExpertShell(get_ui_mode(), boot_theme, ping_fn=portable_ping)
        self.expert_shell.module_requested.connect(self._switch_panel)
        self.expert_shell.agent_changed.connect(self._on_agent_nav_changed)
        self.expert_shell.mode_changed.connect(self.set_ui_mode)
        self.expert_shell.theme_cycle_requested.connect(self._cycle_theme)
        self.expert_shell.skin_changed.connect(self._on_skin_changed)
        self.expert_shell.status_column.module_requested.connect(self._on_status_module_requested)
        # Clic sur une pastille live Wi-Fi/BT/USB -> ouvre l'onglet Connexion
        header = getattr(self.expert_shell, "header", None)
        if header is not None and hasattr(header, "connection_requested"):
            header.connection_requested.connect(lambda _k: self._open_connection_hub())
        self.expert_sidebar = getattr(self.expert_shell, "expert_sidebar", self.expert_shell)
        self.sidebar = self.expert_shell
        self.nav_buttons = self.expert_shell.nav_buttons
        self._mode_switch = self.expert_shell.mode_switch
        self.theme_btn = self.expert_shell.theme_btn
        self.auto_badge = None
        self.cluster_indicator = None

        # === LAYOUT DYNAMIQUE (V33) — ordre persisté appliqué avant construction ===
        self._built_apps: set[str] = set()   # panneaux réellement construits (lazy)
        self._panel_last_switch_ms = 0.0     # dernier temps de switch mesuré
        self._layout_migrated = False
        self._load_layout_state()            # restaure ordre + apps dynamiques

        self.all_app_specs = list_apps()
        self.app_specs = list(self.all_app_specs)
        self._panel_ids = panel_order()

        # === ZONE CENTRALE (dans le shell expert) ===
        # SurfaceStack (chat/monitor/operate/compose) est instancie par
        # expert_shell. La vue 'chat' EST un CenterStage : on l'utilise
        # directement comme zone centrale pour le routage des ~32 apps,
        # evitant le double-CenterStage de l'ancien montage via mount_stage.
        self.surface_stack = self.expert_shell.surface_stack
        self.center_stage = self.surface_stack.view("chat")  # CenterStage interne du stack
        self.panels = self.center_stage.stack
        self._create_panels()
        # La vue chat du stack est deja ce CenterStage : aucun montage separe.
        # Cablage du signal de mode de surface -> swap de la vue centrale.
        self.expert_shell.surface_mode_changed.connect(self.surface_stack.set_mode)

        # === PALETTE DE COMMANDES (Ctrl+K) — refonte Ga-ia ===
        from ui.command_palette import CommandPalette
        from PyQt6.QtGui import QKeySequence, QShortcut
        self.command_palette = CommandPalette(self)
        self.command_palette.app_selected.connect(self.switch_app_by_id)
        self._ctrlk = QShortcut(QKeySequence("Ctrl+K"), self)
        self._ctrlk.activated.connect(
            lambda: self.command_palette.open_at(self.expert_shell.geometry())
        )

        self.inspector = self.expert_shell
        self.status_column = self.expert_shell.status_column
        self.live_creations = self.expert_shell.live_creations
        self.insight_rail = self.expert_shell.insight_rail
        self.preview = self.status_column

        main_layout.addWidget(self.expert_shell, 1)

        # Barre de statut
        self.statusBar().showMessage(f"[SEEDS] Gaia-Opal {GAIA_VERSION} — colonne état active")

        # Toggle preview
        self._preview_visible = True

        # Thème initial : cfg('ui_theme') / cfg('theme') si connu, sinon Orange Rouille
        boot_theme = resolve_boot_theme()
        self._theme_index = THEME_NAMES.index(boot_theme) if boot_theme in THEME_NAMES else 0
        self._font_zoom = 1.0          # V37 — zoom police (base)
        self._base_qss = ""            # V37 — QSS thème, base de la surcouche accessibilité
        self._apply_theme_and_zoom(boot_theme)
        self._apply_widget_theme()
        try:
            self.expert_shell.set_theme_label(boot_theme)
        except Exception:
            pass
        try:
            fp = boot_theme_fingerprint()
            line = (
                f"[Gaia-Opal] thème={fp.get('theme')!r} expected={fp.get('expected')!r} "
                f"wasteland={fp.get('wasteland')} active={fp.get('wasteland_active')} "
                f"skin={fp.get('skin')!r} ok={fp.get('ok')}"
            )
            print(line, flush=True)
            print(line, file=sys.stderr, flush=True)
        except Exception:
            pass

        # V37 — accessibilité : raccourcis clavier globaux + tooltips
        self._install_shortcuts()
        self._install_tooltips()

        # Sélectionner le panneau selon le mode
        self._rebuild_sidebar()
        self._apply_ui_mode(get_ui_mode())
        from core.ui_skin import get_ui_skin

        self.expert_shell.apply_skin(get_ui_skin() or "rail-contextuel")
        from ui.insight_mount import apply_insight_skin

        apply_insight_skin(self.insight_rail)

        # Timer statut (native — pas de sondage :8001)
        self._st_timer = QTimer(self)
        self._st_timer.timeout.connect(self._update_status)
        self._st_timer.start(8000)
        self._auto_pulse = 0
        self._pulse_timer = QTimer(self)
        self._pulse_timer.timeout.connect(self._pulse_autopilot)
        self._pulse_timer.start(900)
        self._update_status()
        self._apply_kernel_status()
        if self._layout_migrated:
            self._save_layout_state()

    def _build_kernel_banner(self) -> QLabel:
        """Bannière de mode dégradé (kernel indisponible) — masquée par défaut."""
        banner = QLabel()
        banner.setObjectName("kernel_banner")
        banner.setWordWrap(True)
        banner.setVisible(False)
        return banner

    def _apply_kernel_status(self) -> None:
        """Affiche la bannière si le kernel a échoué ou est dégradé (UI seule)."""
        st = self._kernel_status or {}
        kernel = st.get("kernel")
        error = st.get("error")
        degraded = bool(st.get("degraded"))
        if kernel is None:
            if st.get("pending") or st.get("booting"):
                self.statusBar().showMessage("Démarrage du kernel…")
                self._kernel_banner.setText("Démarrage du kernel Gaia-OS…")
                self._kernel_banner.setVisible(True)
                return
            msg = "[!] MODE DEGRADE — kernel indisponible : UI seule (apps locales actives)."
            if error:
                msg += f"\n{error}"
            self.statusBar().showMessage("[!] Mode degrade — kernel indisponible")
            self._kernel_banner.setText(msg)
            self._kernel_banner.setVisible(True)
        elif degraded:
            self.statusBar().showMessage("[!] Mode degrade — services kernel partiels")
            self._kernel_banner.setText(
                "[!] MODE DEGRADE — kernel demarre avec des services partiels."
            )
            self._kernel_banner.setVisible(True)
        else:
            self._kernel_banner.setVisible(False)
        try:
            t = get_t()
            bg = t.get("red", "#f07a63")
            fg = t.get("panel", "#171412")
            self._kernel_banner.setStyleSheet(
                f"QLabel#kernel_banner {{ background: {bg}; color: {fg};"
                " padding: 6px 10px; font-weight: 600; }"
            )
        except Exception:
            pass

    def _create_panels(self):
        """Crée les emplacements (PanelSlot) — lazy-load V33.

        Aucun module n'est importé ici : build_panel n'est appelé qu'à la
        première ouverture du panneau (voir _build_panel_at / _switch_panel).
        """
        self._panel_ids = panel_order()
        for app_id in self._panel_ids:
            spec = get_app(app_id)
            if spec is None:
                continue
            slot = PanelSlot(spec.icon, spec.title)
            self.panels.addWidget(slot)
        self._sync_center_entries()

    def _sync_center_entries(self) -> None:
        """Aligne le chrome central (CenterStage._apps) sur l'ordre dynamique."""
        try:
            self.center_stage._apps = [
                s for s in (get_app(i) for i in self._panel_ids) if s is not None
            ]
        except Exception:
            pass

    def _build_panel_at(self, index: int):
        """Construit le panneau à `index` à la première ouverture (lazy-load V33).

        Premier affichage : build_panel(app_id) est appelé ici (jamais au boot),
        puis le PanelSlot est remplacé par le vrai panneau à l'index identique.
        Appels suivants : no-op (panneau déjà construit et mis en cache).
        """
        if index < 0 or index >= len(self._panel_ids):
            return None
        app_id = self._panel_ids[index]
        if app_id in self._built_apps:
            return self.panels.widget(index)
        spec = get_app(app_id)
        try:
            panel = build_panel(app_id)
        except Exception as e:
            panel = PlaceholderPanel(
                spec.title if spec else app_id,
                spec.icon if spec else "?",
                f"{spec.description if spec else ''}\n\nErreur factory: {e}",
            )
        if hasattr(panel, "open_app_requested"):
            panel.open_app_requested.connect(self.switch_app_by_id)
        if hasattr(panel, "preview_requested"):
            panel.preview_requested.connect(self.set_preview)
        if hasattr(panel, "mode_change_requested"):
            panel.mode_change_requested.connect(self.set_ui_mode)
        old = self.panels.widget(index)
        if old is not None:
            self.panels.insertWidget(index, panel)
            self.panels.removeWidget(old)
            old.deleteLater()
        else:
            self.panels.insertWidget(index, panel)
        self._built_apps.add(app_id)
        return panel

    def _rebuild_sidebar(self) -> None:
        """Reconstruit la barre modules expert (chips par agent).
        
        Optimisation: ne reconstruit que si nécessaire (évite les appels redondants).
        """
        if getattr(self, "_sidebar_dirty", False):
            return
        self._sidebar_dirty = True
        if hasattr(self, "expert_shell"):
            self.expert_shell.rebuild()
            self.nav_buttons = self.expert_shell.nav_buttons
        self._sidebar_dirty = False

    def _sync_mode_switches(self, mode: str) -> None:
        if hasattr(self, "expert_shell"):
            self.expert_shell.sync_mode(mode)
        try:
            cube = self.panels.widget(panel_index("cube"))
            if cube is not None and hasattr(cube, "_home") and hasattr(cube._home, "sync_mode"):
                cube._home.sync_mode(mode)
        except Exception:
            pass

    def set_ui_mode(self, mode: str) -> None:
        """Bascule novice <-> expert."""
        mode = set_ui_mode(mode)
        if getattr(self, "_current_ui_mode", None) == mode:
            return
        self._current_ui_mode = mode
        self._apply_ui_mode(mode)
        self._sync_mode_switches(mode)
        self.mode_changed.emit(mode)

    def _apply_ui_mode(self, mode: str) -> None:
        self._rebuild_sidebar()
        novice = mode == MODE_NOVICE
        self.expert_shell.set_chrome_visible(not novice)
        if hasattr(self.expert_shell, "set_nav_visible"):
            self.expert_shell.set_nav_visible(not novice)
        if novice:
            self.switch_app_by_id("cube")
            self.statusBar().showMessage("[SEEDS] Ga-ia — parlez naturellement · [CAM] Média")
            self._verify_novice_ui()
        else:
            if self.panels.currentIndex() == panel_index("cube"):
                self.switch_app_by_id("gaia_hub")
            self.statusBar().showMessage("[i] Mode expert — ergonomie Ga-ia · 24 modules · tiroirs [+]")
        if hasattr(self, "insight_rail"):
            from ui.insight_mount import ensure_insight_visible

            ensure_insight_visible(self.insight_rail)
            self.insight_rail.refresh_all()
        cur = self.panels.currentIndex()
        if 0 <= cur < len(self._panel_ids):
            self._sync_chat_chrome(self._panel_ids[cur])

    def _expand_novice_layout(self) -> None:
        """Legacy — mode simple : shell sans chrome expert (no-op v4)."""
        pass

    def _verify_novice_ui(self) -> None:
        """Avertit si l'ancien Cube 2.5D est encore chargé (build obsolète)."""
        try:
            cube = self.panels.widget(panel_index("cube"))
        except Exception:
            return
        if cube is None or hasattr(cube, "_home"):
            return
        QMessageBox.warning(
            self,
            "Gaia-Opal — mise à jour requise",
            "Interface obsolète détectée (ancien Cube 2.5D).\n\n"
            "Pour obtenir l'interface chat du tutoriel PDF :\n"
            "1. git pull dans le dossier Gaia-Supervisor\n"
            "2. Relancez Lancer-GaiaOpal-Mode-Simple.bat\n\n"
            f"Version installée : {GAIA_VERSION}\n"
            "Si vous utilisez Gaia-Opal-<version>.exe (MSI), recompilez l'installateur.",
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)

    def switch_app_by_id(self, app_id: str) -> None:
        """Bascule vers le panneau correspondant à app_id (lazy-load à l'ouverture)."""
        if not app_id or app_id == "cube":
            idx = panel_index("cube")
            if idx >= 0:
                self._switch_panel(idx)
            return
        if get_ui_mode() == MODE_NOVICE:
            # Passer en expert sans ré-appeler set_ui_mode() (évite boucle gaia_hub).
            from core.ui_mode import set_ui_mode as persist_ui_mode

            persist_ui_mode(MODE_EXPERT)
            self.expert_shell.set_chrome_visible(True)
            self._rebuild_sidebar()
            self._sync_mode_switches(MODE_EXPERT)
            self.mode_changed.emit(MODE_EXPERT)
        idx = panel_index(app_id)
        if idx < 0:
            self.statusBar().showMessage(f"[!] Panneau « {app_id} » absent du layout")
            return
        self._switch_panel(idx)

    def _on_agent_nav_changed(self, agent_id: str) -> None:
        """Sélection d'un agent -> ouvre son module principal (ex. Quotidien -> Calendrier)."""
        if not agent_id:
            return
        if agent_id == "auto":
            self.switch_app_by_id("gaia_hub")
            return
        from core.agents.coverage import apps_for_agent

        apps = apps_for_agent(agent_id)
        if apps:
            self.switch_app_by_id(apps[0])

    def _on_status_module_requested(self, app_id: str) -> None:
        """Ouvre un module depuis une carte de la colonne d'état."""
        self.switch_app_by_id(app_id)
        try:
            from apps.registry import get_app

            spec = get_app(app_id)
            title = spec.title if spec else app_id
        except Exception:
            title = app_id
        self.statusBar().showMessage(f"[STAT] État -> {title}")

    def _open_connection_hub(self) -> None:
        """Ouvre l'onglet Connexion (pastilles live Wi-Fi/BT/USB)."""
        try:
            idx = panel_index("connection_hub")
            self._switch_panel(idx)
            self.statusBar().showMessage("[STAT] Connexion ouverte")
        except Exception as e:
            from core.defect_log import log_defect
            log_defect("open connection_hub", e)

    def set_preview(self, text: str) -> None:
        """Affiche du contenu dans le panneau preview."""
        self.preview.show_content(text)

    def _switch_panel(self, index):
        """Change le panneau actif — lazy-load + temps de switch mesuré (V33).

        Le panneau est construit au premier affichage (build_panel via
        _build_panel_at) ; les switches suivants sont des no-op de lookup.
        Le temps de switch est loggé — critère roadmap : < 100 ms.
        """
        if index < 0 or index >= len(self._panel_ids):
            return
        t0 = time.perf_counter()
        self._build_panel_at(index)  # no-op si déjà construit
        self.center_stage.set_current_index(index)
        if hasattr(self, "expert_shell"):
            self.expert_shell.set_active_panel(index)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        self._panel_last_switch_ms = dt_ms
        app_id = self._panel_ids[index] if index < len(self._panel_ids) else "?"
        self._sync_chat_chrome(app_id)
        flag = " [!] >=100 ms" if dt_ms >= 100.0 else ""
        _logger = get_logger("gaia_opal")
        _logger.debug("switch %s: %.1f ms%s", app_id, dt_ms, flag)
        panel_switch(app_id, index=index, ms=dt_ms, ok=True)

    def _sync_chat_chrome(self, app_id: str) -> None:
        """Masque le chrome shell OU le chrome embarqué sur cube / gaia_hub / chat."""
        from ui.pill_metrics import CHAT_STAGE_APPS

        novice = get_ui_mode() == MODE_NOVICE
        chat_like = app_id in CHAT_STAGE_APPS
        shell_visible = not novice and not chat_like

        if hasattr(self, "expert_shell"):
            self.expert_shell.set_chrome_visible(shell_visible)

        if app_id == "cube":
            try:
                cube = self.panels.widget(panel_index("cube"))
                if cube is not None and hasattr(cube, "set_shell_chrome_visible"):
                    cube.set_shell_chrome_visible(True)
            except Exception:
                pass

        show_embedded = chat_like and not shell_visible
        for chat_app in ("gaia_hub", "chat"):
            try:
                idx = panel_index(chat_app)
                if idx < 0:
                    continue
                panel = self.panels.widget(idx)
                if panel is None:
                    continue
                chat = getattr(panel, "_chat", panel)
                if hasattr(chat, "set_toolbar_visible"):
                    chat.set_toolbar_visible(show_embedded and chat_app in CHAT_STAGE_APPS)
            except Exception:
                pass

    def _toggle_preview(self):
        """Affiche ou cache le panneau preview."""
        self._preview_visible = not self._preview_visible
        self.preview.setVisible(self._preview_visible)

    # ================================================================
    # V33 — PANNEAUX DYNAMIQUES : add/remove à chaud + layout persisté
    # ================================================================
    def add_panel(self, app_id: str, spec=None) -> int:
        """Ajoute un panneau à chaud (V33) : stack + sidebar + layout persisté.

        - app_id : identifiant d'une app connue (registry) — ou nouvelle app
          si `spec` est fourni (AppSpec ou dict {app_id,title,icon,
          description,factory_path,class_name,tools}).
        - Retourne l'index du panneau ; l'index existant si déjà présent ;
          -1 en échec (app inconnue ou spec invalide).
        """
        app_id = str(app_id or "").strip()
        if not app_id:
            return -1
        existing = panel_index(app_id)
        if existing >= 0:
            return existing  # déjà dans le layout
        co = self._coerce_spec(spec)
        if co is not None:
            try:
                register_app(co)
            except Exception:
                return -1
        app = get_app(app_id)
        if app is None:
            return -1  # app inconnue — refuser
        self._panel_ids.append(app_id)
        set_panel_order(self._panel_ids)
        self.panels.addWidget(PanelSlot(app.icon, app.title))
        self._sync_center_entries()
        self._rebuild_sidebar()
        self._save_layout_state()
        self.statusBar().showMessage(f"[+] Panneau ajouté : {app.title}")
        return len(self._panel_ids) - 1

    def remove_panel(self, app_id: str) -> bool:
        """Retire un panneau à chaud (V33) : stack + sidebar + layout persisté.

        Ne retire jamais l'accueil « cube » (mode simple). Retourne False si
        le panneau est absent. Si le panneau actif est retiré, bascule sur
        « chat » (ou le premier panneau restant).
        """
        app_id = str(app_id or "").strip()
        if app_id == "cube":
            return False  # accueil novice protégé
        try:
            idx = self._panel_ids.index(app_id)
        except ValueError:
            return False
        was_current = self.panels.currentIndex() == idx
        w = self.panels.widget(idx)
        if w is not None:
            self.panels.removeWidget(w)
            w.deleteLater()
        self._panel_ids.pop(idx)
        self._built_apps.discard(app_id)
        unregister_app(app_id)  # no-op pour les apps statiques
        set_panel_order(self._panel_ids)
        self._sync_center_entries()
        self._rebuild_sidebar()
        self._save_layout_state()
        app = get_app(app_id)
        self.statusBar().showMessage(f"[-] Panneau retiré : {app.title if app else app_id}")
        if was_current:
            target = ("chat" if "chat" in self._panel_ids
                      else self._panel_ids[0] if self._panel_ids else None)
            if target:
                self.switch_app_by_id(target)
        return True

    @staticmethod
    def _coerce_spec(spec):
        """Normalise un spec AppSpec | dict -> AppSpec (None si invalide)."""
        if spec is None:
            return None
        if isinstance(spec, AppSpec):
            return spec
        if isinstance(spec, dict):
            aid = str(spec.get("app_id", "")).strip()
            if not aid:
                return None
            return AppSpec(
                app_id=aid,
                title=str(spec.get("title") or aid),
                description=str(spec.get("description") or ""),
                icon=str(spec.get("icon") or "[PIECE]"),
                factory_path=str(spec.get("factory_path") or ""),
                class_name=str(spec.get("class_name") or ""),
                tools=list(spec.get("tools") or []),
            )
        return None

    def _layout_path(self) -> Path:
        """state/layout.json sous GAIA_BASE — aucun chemin en dur (NORME)."""
        return Path(GAIA_BASE) / "state" / "layout.json"

    def _save_layout_state(self) -> None:
        """Persiste l'ordre des panneaux + specs dynamiques (atomique, tolérant).

        Écrit via core.state_store (écriture atomique .tmp + os.replace).
        """
        try:
            from core.state_store import write_json
            from dataclasses import asdict
            dynamic = [asdict(s) for s in dynamic_apps()]
            write_json(
                self._layout_path(),
                {"panel_order": list(self._panel_ids), "dynamic": dynamic},
                version=1,
            )
        except Exception as e:
            _logger = get_logger("gaia_opal")
            _logger.warning("layout non persisté: %s", e)

    def _load_layout_state(self) -> None:
        """Applique le layout persisté (ordre + apps dynamiques) — tolérant."""
        try:
            from core.state_store import read_json
            data = read_json(self._layout_path(), default=None) or {}
            for spec_dict in data.get("dynamic") or []:
                co = self._coerce_spec(spec_dict)
                if co is not None:
                    try:
                        register_app(co)
                    except Exception:
                        pass
            ids = data.get("panel_order")
            if isinstance(ids, list) and ids:
                set_panel_order([str(i) for i in ids])
            from apps.registry import ensure_registry_apps_in_layout

            if ensure_registry_apps_in_layout():
                self._layout_migrated = True
        except Exception as e:
            _logger = get_logger("gaia_opal")
            _logger.warning("layout ignoré: %s", e)

    def _cycle_theme(self):
        """Passe au thème suivant."""
        names = THEME_NAMES
        self._theme_index = (self._theme_index + 1) % len(names)
        theme_name = names[self._theme_index]
        self._apply_theme_and_zoom(theme_name)
        self._apply_widget_theme()
        try:
            persist_ui_theme(theme_name)
        except Exception:
            pass
        self.theme_btn.setText(theme_name)
        if hasattr(self, "expert_shell"):
            self.expert_shell.set_theme_label(theme_name)
            self.expert_shell.skin_changed.emit(theme_name)
        self.statusBar().showMessage(f"[ART] Thème: {theme_name}")

    def _on_skin_changed(self, slug: str) -> None:
        from core.ui_skin import get_concept
        from ui.insight_mount import apply_insight_skin

        variant = get_concept(slug)
        label = variant.title if variant else slug
        self.statusBar().showMessage(f"[ART] Accent : {label}")
        if variant and hasattr(self, "insight_rail"):
            from ui.insight_mount import apply_insight_skin

            apply_insight_skin(self.insight_rail)
            self.insight_rail.refresh_all()

    def _apply_widget_theme(self):
        """Réapplique le style aux widgets enfants."""
        t = get_t()
        if hasattr(self, "expert_shell"):
            self.expert_shell.apply_theme(t["panel"], t["line"])
            if hasattr(self.expert_shell, "mode_switch"):
                self.expert_shell.mode_switch.apply_theme()
        if hasattr(self, "center_stage"):
            self.center_stage.apply_theme(t["panel"], t["line"])
        if hasattr(self.status_column, "apply_theme"):
            self.status_column.apply_theme(t["panel"], t["line"])
        # Mode simple (cube) — rafraîchir QSS novice
        try:
            cube = self.panels.widget(panel_index("cube"))
            if cube is not None and hasattr(cube, "apply_theme"):
                cube.apply_theme()
            elif cube is not None and hasattr(cube, "_home") and hasattr(cube._home, "apply_theme"):
                cube._home.apply_theme()
        except Exception:
            pass
        # Recharger styles cartes sur le panneau actif (+ surcouche V37 zoom/focus)
        w = self.panels.currentWidget()
        if w is not None and hasattr(w, "setStyleSheet"):
            try:
                from ui.card_qss import _rebuild_card_qss as CARD_QSS_func
                CARD_QSS = CARD_QSS_func()

                w.setStyleSheet(sanitize_qt_qss(CARD_QSS + access_qss()))
            except Exception:
                pass

    # ================================================================
    # V37 — ACCESSIBILITÉ : raccourcis, zoom police, focus, tooltips
    # ================================================================
    def _apply_theme_and_zoom(self, theme_name: str) -> None:
        """Applique le thème puis concatène la surcouche accessibilité (V37)."""
        apply_theme_opal(self._app, theme_name)
        self._base_qss = self._app.styleSheet()
        self._apply_access_overlay()

    def _apply_access_overlay(self) -> None:
        """QSS zoom police + focus visible, concaténé APRÈS le thème.

        Dans Qt QSS, à spécificité égale la règle postérieure gagne : la
        surcouche (ui.theme.access_qss) surcharge les font-size du thème
        selon ``font_zoom`` et rend le focus visible (bordure accent AA).
        """
        try:
            overlay = access_qss()
        except Exception as e:
            _logger = get_logger("gaia_opal")
            _logger.warning("overlay accessibilité ignoré: %s", e)
            overlay = ""
        self._app.setStyleSheet(sanitize_qt_qss((getattr(self, "_base_qss", "") or "") + overlay))

    def _install_shortcuts(self) -> None:
        """V37 — raccourcis clavier globaux (Ctrl+T/F/Entrée + zoom police)."""
        def sc(seq: str, slot):
            s = QShortcut(QKeySequence(seq), self)
            s.activated.connect(slot)
            return s

        self._sc_panel_next = sc("Ctrl+T", self._next_panel)        # onglet suivant
        self._sc_search = sc("Ctrl+F", self._focus_search)          # recherche
        self._sc_chat_ret = sc("Ctrl+Return", self._chat_send)      # envoi chat
        self._sc_chat_ent = sc("Ctrl+Enter", self._chat_send)       # pavé numérique
        self._sc_zoom_in = sc("Ctrl++", lambda: self._zoom_font(+1))
        self._sc_zoom_in_eq = sc("Ctrl+=", lambda: self._zoom_font(+1))
        self._sc_zoom_out = sc("Ctrl+-", lambda: self._zoom_font(-1))
        self._sc_zoom_reset = sc("Ctrl+0", lambda: self._zoom_font(0))

    def _install_tooltips(self) -> None:
        """V37 — tooltips sur les contrôles principaux (nav sidebar déjà outillée)."""
        try:
            self.theme_btn.setToolTip("[ART] Changer de thème — cycle les 8 palettes")
        except Exception:
            pass
        try:
            self._mode_switch.setToolTip("Basculer mode simple / expert")
        except Exception:
            pass
        try:
            self.auto_badge.setToolTip("État de l'autopilote")
        except Exception:
            pass

    def _next_panel(self) -> None:
        """Ctrl+T — bascule au panneau suivant (onglet navigateur)."""
        if get_ui_mode() == MODE_NOVICE:
            self.statusBar().showMessage("Mode simple : Ctrl+T indisponible (accueil uniquement)")
            return
        if not self._panel_ids:
            return
        cur = self.panels.currentIndex()
        self._switch_panel((cur + 1) % len(self._panel_ids))

    def _focus_search(self) -> None:
        """Ctrl+F — focus le champ de saisie du panneau actif (recherche)."""
        w = self.panels.currentWidget()
        line = w.findChild(QLineEdit) if w is not None else None
        if line is None:
            try:
                from PyQt6.QtWidgets import QTextEdit

                line = w.findChild(QTextEdit) if w is not None else None
            except Exception:
                line = None
        # Repli expert : focus module chips (pas de champ recherche dédié)
        if line is None and get_ui_mode() != MODE_NOVICE:
            line = None
        if line is not None:
            line.setFocus()
            self.statusBar().showMessage("[SEARCH] Recherche — champ du panneau actif")
        else:
            self.statusBar().showMessage("[SEARCH] Aucun champ de recherche dans ce panneau")

    def _chat_send(self) -> None:
        """Ctrl+Entrée — envoie le message chat (ou ouvre le chat pour saisir)."""
        if get_ui_mode() == MODE_NOVICE:
            self.statusBar().showMessage("[SAY] Mode simple : parlez à Ga-ia depuis l'accueil")
            return
        w = self.panels.currentWidget()
        if w is not None and hasattr(w, "_input") and hasattr(w, "_send_message"):
            if w._input.text().strip():
                w._send_message()
                return
        idx = panel_index("chat")
        if idx < 0:
            self.statusBar().showMessage("[SAY] Panneau chat absent")
            return
        panel = self.panels.widget(idx)
        if panel is None:
            self._build_panel_at(idx)
            panel = self.panels.widget(idx)
        if panel is None:
            return
        inp = getattr(panel, "_input", None)
        if inp is not None and inp.text().strip():
            panel._send_message()
        else:
            self._switch_panel(idx)
            if inp is not None:
                inp.setFocus()
            self.statusBar().showMessage("[SAY] Chat — saisissez puis Ctrl+Entrée pour envoyer")

    def _zoom_font(self, direction: int) -> None:
        """Ctrl+Plus / Ctrl+Moins / Ctrl+0 — zoom de police global (0.8 -> 1.6)."""
        if direction == 0:
            zoom = 1.0
        else:
            zoom = round(min(1.6, max(0.8, self._font_zoom + 0.1 * direction)), 2)
        self._font_zoom = set_font_zoom(zoom)
        self._apply_access_overlay()
        self._apply_widget_theme()  # rafraîchit CARD_QSS + overlay sur le panneau actif
        self.statusBar().showMessage(
            f"[AZ] Police ×{self._font_zoom:.2f} — Ctrl+0 pour réinitialiser"
        )

    def _pulse_autopilot(self):
        """Pulse léger du badge Autopilot."""
        try:
            from core import autopilot as ap
            on = ap.is_enabled()
        except Exception:
            on = False
        if hasattr(self, "expert_shell") and hasattr(self.expert_shell.header, "auto_toggle"):
            try:
                self.expert_shell.header.auto_toggle.blockSignals(True)
                self.expert_shell.header.auto_toggle.setChecked(on)
                self.expert_shell.header.auto_toggle.blockSignals(False)
            except Exception:
                pass
        elif hasattr(self, "auto_badge"):
            self._auto_pulse = (getattr(self, "_auto_pulse", 0) + 1) % 2
            if on:
                mark = "*" if self._auto_pulse else "o"
                self.auto_badge.setText(f"{mark} Autopilot ON")
            else:
                self.auto_badge.setText("Autopilot OFF")

    def _update_status(self):
        """Met à jour la barre de statut (native — pas de :8001)."""
        try:
            pc_ok = True
            try:
                mini_ip = str(cfg("node_minipc_ip", "10.0.0.2"))
            except Exception:
                mini_ip = "10.0.0.2"
            mini_ok = portable_ping(mini_ip, timeout=0.5)
            rj45 = "OK" if pc_ok and mini_ok else "partiel" if pc_ok or mini_ok else "hors-ligne"
            try:
                from core import autopilot as ap
                auto = "AUTO" if ap.is_enabled() else "manuel"
            except Exception:
                auto = "manuel"
            self.statusBar().showMessage(
                f"Native · apps locales  |  RJ45 {rj45}  |  {auto}  |  {current_theme()}"
            )
            if hasattr(self, "expert_sidebar"):
                level = "ok" if rj45 == "OK" else "warn" if rj45 == "partiel" else "err"
                self.expert_sidebar.set_cluster_status(f"RJ45 · {rj45}", level)
        except Exception as exc:  # V39 — le timer de statut ne tue jamais l'UI
            report_exception(exc, contexte="timer statut")

    def closeEvent(self, ev):
        """Arrêt propre."""
        try:
            self._save_layout_state()  # V33 — persiste l'ordre des panneaux
        except Exception:
            pass
        try:
            cube = self.panels.widget(panel_index("cube"))
            if cube and hasattr(cube, "stop"):
                cube.stop()
        except Exception:
            pass
        try:
            self._st_timer.stop()
        except Exception:
            pass
        try:
            self._pulse_timer.stop()
        except Exception:
            pass
        try:
            self.expert_shell.stop_timers()
        except Exception:
            pass
        ev.accept()
        _shutdown_kernel()


def _boot_kernel() -> dict:
    """Amorce Gaia-OS (kernel + ToolRegistry) — sans serveur web.

    Boot AVANT la UI. Ne lève jamais : en cas d'échec, retourne un statut
    dégradé (kernel None) et la UI démarre seule avec une bannière.
    """
    status: dict = {"kernel": None, "degraded": False, "error": None, "report": ""}
    try:
        from kernel import boot_os, get_kernel
        k = get_kernel()
        if k is not None and k.is_running:
            status["kernel"] = k
        else:
            result = boot_os(root=str(HERE), discover=True) or {}
            status["report"] = str(result.get("boot_log") or "")
            status["kernel"] = result.get("kernel") or get_kernel()
        if status["kernel"] is not None:
            if getattr(status["kernel"], "state", None) == "degraded":
                status["degraded"] = True
    except Exception as exc:
        status["error"] = f"{type(exc).__name__}: {exc}"
        status["kernel"] = None
        _logger = get_logger("gaia_opal")
        _logger.error("Boot kernel partiel: %s", exc)
    return status


def _shutdown_kernel():
    """Arrêt ordonné : services stoppés puis boot.lock libéré (idempotent)."""
    try:
        from kernel import get_kernel
        k = get_kernel()
        if k and k.is_running:
            k.shutdown()
    except Exception:
        pass
    try:
        from kernel.boot import release_boot_lock
        release_boot_lock(HERE)
    except Exception:
        pass


def force_toplevel_window(win) -> None:
    """Évite SplashScreen / Tool : EnumWindows et la barre des tâches voient un Window."""
    try:
        win.setWindowFlag(Qt.WindowType.Window, True)
        win.setWindowFlag(Qt.WindowType.SplashScreen, False)
        win.setWindowFlag(Qt.WindowType.Tool, False)
        win.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, False)
    except Exception:
        pass


def clamp_window_to_screen(win, app=None) -> None:
    """SHOW_OK + EnumWindows vide : ramène hors écran / géométrie nulle sur l'écran primaire."""
    from core.opal_boot import clamp_rect_to_available

    screen = None
    try:
        screen = win.screen()
    except Exception:
        screen = None
    if screen is None:
        app = app or QApplication.instance()
        try:
            screen = app.primaryScreen() if app is not None else None
        except Exception:
            screen = None
    if screen is None:
        return
    try:
        avail = screen.availableGeometry()
        fg = win.frameGeometry()
    except Exception:
        return
    x, y, w, h = clamp_rect_to_available(
        fg.x(),
        fg.y(),
        fg.width(),
        fg.height(),
        avail.x(),
        avail.y(),
        avail.width(),
        avail.height(),
        min_w=900,
        min_h=600,
    )
    if (x, y, w, h) == (fg.x(), fg.y(), fg.width(), fg.height()):
        return
    try:
        win.setGeometry(x, y, w, h)
    except Exception:
        try:
            win.move(x, y)
            win.resize(w, h)
        except Exception:
            pass


def _close_in_process_splash_widgets(app=None) -> None:
    app = app or QApplication.instance()
    if app is None:
        return
    try:
        for w in app.topLevelWidgets():
            try:
                if int(w.windowFlags()) & int(Qt.WindowType.SplashScreen):
                    w.close()
            except Exception:
                pass
    except Exception:
        pass


def present_main_window(win, app=None) -> int:
    """Rend la fenêtre principale visible (HWND / MainWindowHandle ≠ 0).

    Pompe la file Qt pour que Windows enregistre le HWND avant `app.exec()`.
    Journalise winId / titre / platform / géométrie sur stderr (tee `gaia-ui-stderr.log`).
    """
    from core.opal_boot import dismiss_boot_splash

    title = ""
    try:
        title = str(win.windowTitle() or "")
    except Exception:
        title = ""
    if "Gaia" not in title and "Opal" not in title:
        try:
            win.setWindowTitle(f"Gaia-Opal · {GAIA_VERSION}")
        except Exception:
            pass
    force_toplevel_window(win)
    try:
        dismiss_boot_splash()
    except Exception:
        pass
    _close_in_process_splash_widgets(app)
    try:
        win.setWindowState(win.windowState() & ~Qt.WindowState.WindowMinimized)
    except Exception:
        pass
    try:
        win.showNormal()
    except Exception:
        win.show()
    clamp_window_to_screen(win, app=app)
    try:
        win.raise_()
    except Exception:
        pass
    try:
        win.activateWindow()
    except Exception:
        pass
    try:
        win.setWindowState(win.windowState() | Qt.WindowState.WindowActive)
    except Exception:
        pass
    hwnd = 0
    try:
        hwnd = int(win.winId())
    except Exception:
        hwnd = 0
    app = app or QApplication.instance()
    if app is not None:
        try:
            app.processEvents()
        except Exception:
            pass
        try:
            hwnd = int(win.winId()) or hwnd
        except Exception:
            pass
    plat = ""
    try:
        plat = str(app.platformName()) if app is not None else ""
    except Exception:
        plat = os.environ.get("QT_QPA_PLATFORM", "")
    visible = False
    try:
        visible = bool(win.isVisible())
    except Exception:
        visible = False
    geo = ""
    try:
        g = win.frameGeometry()
        geo = f"{g.x()},{g.y()},{g.width()}x{g.height()}"
    except Exception:
        geo = "?"
    qpa = os.environ.get("QT_QPA_PLATFORM", "")
    line = (
        f"[Gaia-Opal] fenêtre titre={win.windowTitle()!r} winId={hwnd} "
        f"visible={visible} platform={plat} qpa={qpa!r} geo={geo} "
        f"python={sys.executable}"
    )
    try:
        print(line, flush=True)
        print(line, file=sys.stderr, flush=True)
    except Exception:
        pass
    if sys.platform == "win32" and hwnd:
        try:
            import ctypes

            user32 = ctypes.windll.user32
            SW_SHOW = 5
            SW_RESTORE = 9
            GWL_EXSTYLE = -20
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080
            HWND_TOP = 0
            SWP_NOSIZE = 0x0001
            SWP_NOMOVE = 0x0002
            SWP_SHOWWINDOW = 0x0040
            SWP_FRAMECHANGED = 0x0020
            user32.ShowWindow(hwnd, SW_SHOW)
            user32.ShowWindow(hwnd, SW_RESTORE)
            style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            style = (style | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
            user32.SetWindowPos(
                hwnd,
                HWND_TOP,
                0,
                0,
                0,
                0,
                SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW | SWP_FRAMECHANGED,
            )
            user32.SetForegroundWindow(hwnd)
        except Exception as exc:  # noqa: BLE001
            try:
                print(f"[Gaia-Opal] ShowWindow/SetForegroundWindow: {exc}", file=sys.stderr, flush=True)
            except Exception:
                pass
    if hwnd == 0:
        try:
            from crash_guard import write_crash

            err = RuntimeError(
                "fenêtre Qt sans HWND (winId=0) — pas de MainWindowHandle ; "
                f"platform={plat} visible={visible} python={sys.executable}"
            )
            write_crash(type(err), err, err.__traceback__, origin="present_main_window")
        except Exception:
            pass
        try:
            print("[Gaia-Opal] ERREUR: winId=0 — voir logs/gaia-ui-stderr.log et logs/gaia_crash.log", file=sys.stderr, flush=True)
        except Exception:
            pass
    return hwnd


def show_boot_placeholder(app, title: str | None = None):
    """Fenêtre Qt minimale AVANT GaiaOpalWindow() — HWND même si le ctor bloque."""
    from PyQt6.QtWidgets import QLabel

    win = QMainWindow()
    win.setObjectName("gaia_boot_placeholder")
    win.setWindowTitle(title or f"Gaia-Opal · {GAIA_VERSION}")
    force_toplevel_window(win)
    win.setMinimumSize(900, 600)
    win.resize(1100, 720)
    lab = QLabel("Démarrage Gaia-Opal…")
    lab.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lab.setObjectName("muted")
    win.setCentralWidget(lab)
    present_main_window(win, app=app)
    return win


def install_qt_stderr_handler(app) -> None:
    """Messages Qt (plugin platform, QSS…) → stderr / gaia-ui-stderr.log."""
    try:
        from PyQt6.QtCore import QtMsgType, qInstallMessageHandler
    except Exception:
        return

    def _qt_msg(mode, _ctx, msg):
        tag = "Qt"
        try:
            if mode == QtMsgType.QtFatalMsg:
                tag = "Qt-FATAL"
            elif mode == QtMsgType.QtCriticalMsg:
                tag = "Qt-CRIT"
            elif mode == QtMsgType.QtWarningMsg:
                tag = "Qt-WARN"
        except Exception:
            pass
        try:
            print(f"[{tag}] {msg}", file=sys.stderr, flush=True)
        except Exception:
            pass

    try:
        qInstallMessageHandler(_qt_msg)
    except Exception:
        pass
    try:
        print(
            f"[Gaia-Opal] Qt platform={app.platformName()} "
            f"python={sys.executable} base={getattr(sys, '_base_executable', '')}",
            file=sys.stderr,
            flush=True,
        )
    except Exception:
        pass


def prepare_qt_platform() -> None:
    """Bureau Windows : forcer le plugin `windows` (offscreen/minimal = CI)."""
    test_mode = os.environ.get("GAIA_TEST_MODE") == "1" or os.environ.get("GAIA_SIM") == "1"
    if test_mode or sys.platform != "win32":
        return
    from core.opal_boot import normalize_win32_qt_platform

    current = os.environ.get("QT_QPA_PLATFORM")
    wanted = normalize_win32_qt_platform(current, test_mode=False)
    if wanted != (current or "").strip():
        try:
            print(
                f"[Gaia-Opal] QT_QPA_PLATFORM={current!r} → {wanted!r} (desktop Windows)",
                file=sys.stderr,
                flush=True,
            )
        except Exception:
            pass
    os.environ["QT_QPA_PLATFORM"] = wanted


# ====================================================================
# 5) ENTRY POINT
# ====================================================================
def main():
    try:
        from core.error_log import install as install_error_log
        install_error_log()
    except Exception:
        pass

    # Initialisation du logger structuré (fichier JSON + console)
    try:
        setup_logging()
    except Exception:
        pass

    # V39 — anti-crash UI : excepthook + unraisablehook + thread hook
    # (dialog QMessageBox si UI visible, log structuré, l'app ne quitte PAS)
    try:
        install_anti_crash()
    except Exception:
        pass

    try:
        from core.gaia_real_env import apply_real_backends
        apply_real_backends()
    except Exception:
        try:
            from core.network_backend_pref import apply_backend_env
            apply_backend_env()
        except Exception:
            pass

    try:
        print(
            f"[Gaia-Opal] ui start python={sys.executable} "
            f"base={getattr(sys, '_base_executable', '')} argv={sys.argv!r}",
            flush=True,
        )
        print(
            f"[Gaia-Opal] ui start python={sys.executable} "
            f"base={getattr(sys, '_base_executable', '')}",
            file=sys.stderr,
            flush=True,
        )
    except Exception:
        pass

    # Fenêtre d'abord : le ctor GaiaOpalWindow et boot_os/Gaialyzer ne doivent
    # pas retarder le HWND (sinon MainWindowHandle=0 pendant 25 s+).
    from core.opal_boot import dismiss_boot_splash, ensure_qt_fonts_dir

    ensure_qt_fonts_dir()
    prepare_qt_platform()
    app = QApplication(sys.argv)
    app.setApplicationName("Gaia-Opal")
    app.setApplicationVersion(GAIA_VERSION)
    app.setOrganizationName("Gaia")
    install_qt_stderr_handler(app)
    from ui.ui_typography import apply_app_font

    apply_app_font(app)
    try:
        dismiss_boot_splash()
    except Exception:
        pass
    placeholder = show_boot_placeholder(app)
    win = GaiaOpalWindow(app, kernel_status={"kernel": None, "degraded": False, "error": None, "pending": True})
    present_main_window(win, app=app)
    try:
        placeholder.close()
    except Exception:
        pass

    def _apply_kernel():
        status = _boot_kernel()
        _logger = get_logger("gaia_opal")
        if status.get("kernel") is None:
            _logger.warning("Mode dégradé — UI seule. Erreur kernel: %s", status.get("error"))
        elif status.get("degraded"):
            _logger.warning("Kernel démarré en mode dégradé — UI avec bannière.")
        else:
            _logger.info("Kernel prêt — UI visible.")
        win._kernel_status = status
        try:
            win._apply_kernel_status()
        except Exception:
            pass
        present_main_window(win, app=app)

    QTimer.singleShot(0, _apply_kernel)
    code = app.exec()
    _shutdown_kernel()
    sys.exit(code)


if __name__ == "__main__":
    main()
