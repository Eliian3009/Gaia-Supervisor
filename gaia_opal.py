"""Gaia-Opal — Interface desktop native pour Gaia-OS (style Hermes Desktop).
Layout 3 Panels : Sidebar + Zone centrale + Preview.
Thèmes commutable à chaud — défaut Orange Rouille.
PyQt6 / offline / Trust=0.
"""
import bootstrap  # premier import — sys.path repo/core/modules, kernel/ hors path
import sys, os, json
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame, QListWidget,
    QListWidgetItem, QSplitter, QSizePolicy, QMenu, QSystemTrayIcon,
    QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import QIcon, QFont, QPalette, QColor, QPainter, QPixmap, QAction
from apps.registry import (
    build_panel,
    expert_nav_groups,
    list_apps,
    panel_index,
)
from core.ui_mode import MODE_NOVICE, get_ui_mode, set_ui_mode
from core.gaia_common import GAIA_VERSION, cfg
from ui.status_column import StatusColumn
from ui.expert_sidebar import ExpertSidebar
from ui.center_stage import CenterStage
from ui.controls import ModeSwitch
from ui.live_creations import LiveCreations
from ui.themes import (
    THEMES,
    THEME_NAMES,
    THEME_DEFAULT,
    apply_theme_opal,
    get_t,
    set_theme,
)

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
        """Vérifie la connectivité RJ45 PC ↔ Mini-PC (IPs depuis gc.cfg)."""
        pc_ip, mini_ip = self._node_ips()
        self._nodes["PC"]["ip"] = pc_ip
        self._nodes["Mini-PC"]["ip"] = mini_ip
        self._nodes["PC"]["status"] = "online"  # nœud local : toujours présent
        self._nodes["Mini-PC"]["status"] = (
            "online" if portable_ping(mini_ip, timeout=0.5) else "offline"
        )
        self.update()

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
        self.setFixedWidth(220)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        self._header = QLabel("🔍 Preview")
        self._header.setObjectName("muted")
        layout.addWidget(self._header)
        self._content = QLabel("Sélectionne un élément\npour l'apercevoir")
        self._content.setObjectName("muted")
        self._content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._content, 1)
        self.setVisible(True)

    def show_content(self, text, kind="text"):
        if kind and kind != "text":
            self._header.setText(f"🔍 {kind}")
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
        self.setMinimumSize(900, 600)
        self.resize(1100, 720)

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

        # === SIDEBAR EXPERT ===
        self.expert_sidebar = ExpertSidebar(get_ui_mode(), THEME_DEFAULT)
        self.expert_sidebar.module_requested.connect(self._switch_panel)
        self.expert_sidebar.mode_changed.connect(self.set_ui_mode)
        self.expert_sidebar.theme_cycle_requested.connect(self._cycle_theme)
        self.sidebar = self.expert_sidebar  # alias compat
        self.nav_buttons = self.expert_sidebar.nav_buttons
        self._mode_switch = self.expert_sidebar.mode_switch
        self.theme_btn = self.expert_sidebar.theme_btn
        self.auto_badge = self.expert_sidebar.auto_badge
        self.cluster_indicator = None  # legacy — chip RJ45 dans sidebar

        self.all_app_specs = list_apps()
        self.app_specs = list(self.all_app_specs)

        # === SPLITTER (Main + Preview) ===
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        # === ZONE CENTRALE ===
        self.center_stage = CenterStage()
        self.panels = self.center_stage.stack
        self._create_panels()

        # === COLONNE DROITE (état permanent) ===
        self.status_column = StatusColumn(ping_fn=portable_ping)
        self.preview = self.status_column  # alias compat panels
        self.status_column.module_requested.connect(self._on_status_module_requested)

        # === PANNEAU LIVE CRÉATIONS (feed images en temps réel) ===
        self.live_creations = LiveCreations()

        self.splitter.addWidget(self.center_stage)
        self.splitter.addWidget(self.status_column)
        self.splitter.addWidget(self.live_creations)
        self.splitter.setStretchFactor(0, 4)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setStretchFactor(2, 1)
        self.splitter.setSizes([680, StatusColumn.WIDTH, LiveCreations.WIDTH])

        main_layout.addWidget(self.expert_sidebar)
        main_layout.addWidget(self.splitter, 1)

        # Barre de statut
        self.statusBar().showMessage(f"🌱 Gaia-Opal {GAIA_VERSION} — colonne état active")

        # Toggle preview
        self._preview_visible = True

        # Thème initial (index aligné sur THEME_DEFAULT pour éviter 1er clic no-op)
        self._theme_index = THEME_NAMES.index(THEME_DEFAULT) if THEME_DEFAULT in THEME_NAMES else 0
        apply_theme_opal(self._app, THEME_DEFAULT)
        self._apply_widget_theme()

        # Sélectionner le panneau selon le mode
        self._rebuild_sidebar()
        self._apply_ui_mode(get_ui_mode())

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
            msg = "⚠ MODE DÉGRADÉ — kernel indisponible : UI seule (apps locales actives)."
            if error:
                msg += f"\n{error}"
            self.statusBar().showMessage("⚠ Mode dégradé — kernel indisponible")
            self._kernel_banner.setText(msg)
            self._kernel_banner.setVisible(True)
        elif degraded:
            self.statusBar().showMessage("⚠ Mode dégradé — services kernel partiels")
            self._kernel_banner.setText(
                "⚠ MODE DÉGRADÉ — kernel démarré avec des services partiels."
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
        """Crée les panneaux enregistrés dans apps.registry."""
        for spec in self.all_app_specs:
            try:
                panel = build_panel(spec.app_id)
            except Exception as e:
                panel = PlaceholderPanel(spec.title, spec.icon, f"{spec.description}\n\nErreur factory: {e}")
            if hasattr(panel, "open_app_requested"):
                panel.open_app_requested.connect(self.switch_app_by_id)
            if hasattr(panel, "preview_requested"):
                panel.preview_requested.connect(self.set_preview)
            if hasattr(panel, "mode_change_requested"):
                panel.mode_change_requested.connect(self.set_ui_mode)
            self.panels.addWidget(panel)

    def _rebuild_sidebar(self) -> None:
        """Reconstruit la navigation expert (groupes repliables)."""
        if hasattr(self, "expert_sidebar"):
            self.expert_sidebar.rebuild()
            self.nav_buttons = self.expert_sidebar.nav_buttons

    def _sync_mode_switches(self, mode: str) -> None:
        if hasattr(self, "_mode_switch"):
            self._mode_switch.sync_mode(mode)
        try:
            cube = self.panels.widget(panel_index("cube"))
            if cube is not None and hasattr(cube, "_home") and hasattr(cube._home, "sync_mode"):
                cube._home.sync_mode(mode)
        except Exception:
            pass

    def set_ui_mode(self, mode: str) -> None:
        """Bascule novice ↔ expert."""
        mode = set_ui_mode(mode)
        self._apply_ui_mode(mode)
        self._sync_mode_switches(mode)
        self.mode_changed.emit(mode)

    def _apply_ui_mode(self, mode: str) -> None:
        self._rebuild_sidebar()
        novice = mode == MODE_NOVICE
        self.expert_sidebar.setVisible(not novice)
        self.status_column.setVisible(not novice)
        self.live_creations.setVisible(not novice)
        if novice:
            self.switch_app_by_id("cube")
            self._expand_novice_layout()
            self.statusBar().showMessage("🌱 Mode simple — parlez à Ga-ia")
            self._verify_novice_ui()
        else:
            self.expert_sidebar.setFixedWidth(ExpertSidebar.WIDTH)
            self.status_column.setVisible(True)
            self.status_column.setFixedWidth(StatusColumn.WIDTH)
            self.status_column.setMaximumWidth(StatusColumn.WIDTH)
            self.live_creations.setVisible(True)
            self.splitter.setStretchFactor(0, 4)
            self.splitter.setStretchFactor(1, 1)
            self.splitter.setStretchFactor(2, 1)
            self.splitter.setSizes([680, StatusColumn.WIDTH, LiveCreations.WIDTH])
            if self.panels.currentIndex() == panel_index("cube"):
                self.switch_app_by_id("chat")
            self.statusBar().showMessage("⚙ Mode expert — modules organisés")

    def _expand_novice_layout(self) -> None:
        """Mode simple : chat plein écran sans colonne d'état."""
        self.status_column.setMaximumWidth(0)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)
        w = max(self.splitter.width(), self.width() - 40, 900)
        self.splitter.setSizes([w, 0])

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
        if get_ui_mode() == MODE_NOVICE:
            self._expand_novice_layout()

    def switch_app_by_id(self, app_id: str) -> None:
        """Bascule vers le panneau correspondant à app_id."""
        if get_ui_mode() == MODE_NOVICE and app_id != "cube":
            return
        idx = panel_index(app_id)
        self._switch_panel(idx)

    def _on_status_module_requested(self, app_id: str) -> None:
        """Ouvre un module depuis une carte de la colonne d'état."""
        self.switch_app_by_id(app_id)
        try:
            from apps.registry import get_app

            spec = get_app(app_id)
            title = spec.title if spec else app_id
        except Exception:
            title = app_id
        self.statusBar().showMessage(f"📊 État → {title}")

    def set_preview(self, text: str) -> None:
        """Affiche du contenu dans le panneau preview."""
        self.preview.show_content(text)

    def _switch_panel(self, index):
        """Change le panneau actif."""
        self.center_stage.set_current_index(index)
        if hasattr(self, "expert_sidebar"):
            self.expert_sidebar.set_active_panel(index)

    def _toggle_preview(self):
        """Affiche ou cache le panneau preview."""
        self._preview_visible = not self._preview_visible
        self.preview.setVisible(self._preview_visible)

    def _cycle_theme(self):
        """Passe au thème suivant."""
        names = THEME_NAMES
        self._theme_index = (self._theme_index + 1) % len(names)
        theme_name = names[self._theme_index]
        apply_theme_opal(self._app, theme_name)
        self._apply_widget_theme()
        self.theme_btn.setText(theme_name)
        if hasattr(self, "expert_sidebar"):
            self.expert_sidebar.set_theme_label(theme_name)
        self.statusBar().showMessage(f"🎨 Thème: {theme_name}")

    def _apply_widget_theme(self):
        """Réapplique le style aux widgets enfants."""
        t = get_t()
        if hasattr(self, "expert_sidebar"):
            self.expert_sidebar.apply_theme(t["panel"], t["line"])
            if hasattr(self.expert_sidebar, "mode_switch"):
                self.expert_sidebar.mode_switch.apply_theme()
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
        # Recharger styles cartes sur le panneau actif
        w = self.panels.currentWidget()
        if w is not None and hasattr(w, "setStyleSheet"):
            try:
                from ui.card_styles import CARD_QSS

                w.setStyleSheet(CARD_QSS)
            except Exception:
                pass

    def _pulse_autopilot(self):
        """Pulse léger du badge Autopilot."""
        try:
            from core import autopilot as ap
            on = ap.is_enabled()
        except Exception:
            on = False
        if hasattr(self, "expert_sidebar"):
            self.expert_sidebar.set_autopilot_badge(on)
        elif hasattr(self, "auto_badge"):
            self._auto_pulse = (getattr(self, "_auto_pulse", 0) + 1) % 2
            if on:
                mark = "●" if self._auto_pulse else "○"
                self.auto_badge.setText(f"{mark} Autopilot ON")
            else:
                self.auto_badge.setText("Autopilot OFF")

    def _update_status(self):
        """Met à jour la barre de statut (native — pas de :8001)."""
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

    def closeEvent(self, ev):
        """Arrêt propre."""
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
            self.status_column.stop_timers()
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
        print(f"[Gaia-Opal] Boot kernel partiel: {exc}")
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


# ====================================================================
# 5) ENTRY POINT
# ====================================================================
def main():
    try:
        from core.error_log import install as install_error_log
        install_error_log()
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

    kernel_status = _boot_kernel()
    if kernel_status.get("kernel") is None:
        print(f"[Gaia-Opal] Mode dégradé — UI seule. Erreur kernel: {kernel_status.get('error')}")
    elif kernel_status.get("degraded"):
        print("[Gaia-Opal] Kernel démarré en mode dégradé — UI avec bannière.")
    else:
        print("[Gaia-Opal] Kernel prêt — démarrage UI.")

    app = QApplication(sys.argv)
    app.setApplicationName("Gaia-Opal")
    app.setApplicationVersion(GAIA_VERSION)
    app.setOrganizationName("Gaia")
    win = GaiaOpalWindow(app, kernel_status=kernel_status)
    win.show()
    code = app.exec()
    _shutdown_kernel()
    sys.exit(code)


if __name__ == "__main__":
    main()
