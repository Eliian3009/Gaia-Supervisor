"""Gaia-Opal — Interface desktop native pour Gaia-OS (style Hermes Desktop).
Layout 3 Panels : Sidebar + Zone centrale + Preview.
3 thèmes commutable à chaud : Claude Sepia, Gaia Crystal, Ga-ia Violet.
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
from ui.status_column import StatusColumn
from ui.controls import ModeSwitch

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

# ====================================================================
# 1) THÈMES (palettes commutables)
# ====================================================================
THEMES = {
    "Claude Sepia": {
        "name": "Claude Sepia",
        "desc": "Brun chaud, bleu doux",
        "bg":       "#1c1917",
        "panel":    "#171412",
        "panel2":   "#292524",
        "line":     "#292524",
        "accent":   "#3b82f6",
        "accent2":  "#60a5fa",
        "ink":      "#e7e5e4",
        "muted":    "#a8a29e",
        "sel":      "#44403c",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#d4a853",
        "purple":   "#9b6bff",
    },
    "Gaia Crystal": {
        "name": "Gaia Crystal",
        "desc": "Bleu profond, vert crystalin",
        "bg":       "#0a0e12",
        "panel":    "#141a20",
        "panel2":   "#1c2430",
        "line":     "#2a3548",
        "accent":   "#a8ffd0",
        "accent2":  "#6eaa8a",
        "ink":      "#e0e4e8",
        "muted":    "#8896a8",
        "sel":      "#1e2a3a",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#d4a853",
        "purple":   "#9b6bff",
    },
    "Ga-ia Violet": {
        "name": "Ga-ia Violet",
        "desc": "Violet profond, mauve",
        "bg":       "#120c1a",
        "panel":    "#1a1225",
        "panel2":   "#261a36",
        "line":     "#332547",
        "accent":   "#c084fc",
        "accent2":  "#a855f7",
        "ink":      "#ece3f5",
        "muted":    "#a392b8",
        "sel":      "#2e1f42",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#fbbf24",
        "purple":   "#c084fc",
    }
}

THEME_NAMES = list(THEMES.keys())
THEME_DEFAULT = "Gaia Crystal"


def apply_theme_opal(app_or_widget, theme_name=None):
    """Applique un thème à l'application ou un widget.
    Si theme_name=None, conserve le thème actuel.
    Retourne le dict du thème appliqué."""
    if theme_name is None:
        theme_name = getattr(apply_theme_opal, "_current", THEME_DEFAULT)
    t = THEMES.get(theme_name, THEMES[THEME_DEFAULT])
    apply_theme_opal._current = theme_name

    qss = f"""
    QMainWindow {{ background:{t['bg']}; }}
    QWidget {{ background:{t['bg']}; color:{t['ink']}; font-family:'Segoe UI',sans-serif; }}
    QFrame, QSplitter::handle {{ background:{t['panel']}; }}
    QLabel {{ color:{t['ink']}; background:transparent; }}
    QLabel#title {{ font-size:16px; font-weight:600; color:{t['accent']}; }}
    QLabel#brand {{ font-size:28px; font-weight:700; color:{t['accent']}; background:transparent; }}
    QLabel#muted {{ color:{t['muted']}; font-size:11px; }}
    QLabel#status {{ color:{t['muted']}; font-size:10px; background:transparent; }}
    QPlainTextEdit {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']};
                     border-radius:6px; padding:6px; }}
    QPushButton {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']};
                  border-radius:6px; padding:6px 12px; font-size:12px; }}
    QPushButton:hover {{ background:{t['line']}; border-color:{t['accent']}; }}
    QPushButton#primary {{
        background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {t['accent']}, stop:1 {t['accent2']});
        color: {t['bg']}; font-weight:600; border:none; border-radius:8px;
        padding:7px 14px;
    }}
    QPushButton#primary:hover {{
        background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {t['accent2']}, stop:1 {t['accent']});
    }}
    QPushButton#primary:pressed {{ padding-top:8px; padding-bottom:6px; }}
    QPushButton#theme {{ background:transparent; border:1px solid {t['line']};
                        border-radius:14px; padding:4px 10px; font-size:10px; }}
    QPushButton#theme:hover {{ border-color:{t['accent']}; color:{t['accent']}; }}
    QPushButton#nav {{ background:transparent; border:none; border-radius:6px;
                      padding:8px; text-align:left; font-size:12px; }}
    QPushButton#nav:hover {{ background:{t['sel']}; }}
    QPushButton#nav:checked {{ background:{t['sel']}; border-left:3px solid {t['accent']}; color:{t['accent']}; }}
    QListWidget {{ background:{t['panel']}; border:none; outline:none; }}
    QListWidget::item {{ background:{t['panel']}; color:{t['muted']}; padding:8px; border-radius:4px; }}
    QListWidget::item:selected {{ background:{t['sel']}; color:{t['accent']}; }}
    QLineEdit {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']};
                border-radius:6px; padding:6px; }}
    QTextEdit {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']};
                border-radius:6px; padding:6px; }}
    QScrollArea {{ border:none; background:transparent; }}
    QScrollBar:vertical {{ width:6px; background:{t['bg']}; }}
    QScrollBar::handle:vertical {{ background:{t['line']}; border-radius:3px; min-height:20px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
    QSplitter::handle {{ width:2px; background:{t['line']}; }}
    QStatusBar {{ background:{t['panel']}; color:{t['muted']}; font-size:10px; border-top:1px solid {t['line']}; }}
    QToolTip {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']}; }}
    """
    if isinstance(app_or_widget, QApplication):
        app_or_widget.setStyle("Fusion")
        p = QPalette()
        p.setColor(QPalette.ColorRole.Window, QColor(t['bg']))
        p.setColor(QPalette.ColorRole.WindowText, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Base, QColor(t['panel']))
        p.setColor(QPalette.ColorRole.AlternateBase, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.Text, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Button, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.ButtonText, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Highlight, QColor(t['accent']))
        p.setColor(QPalette.ColorRole.HighlightedText, QColor(t['bg']))
        p.setColor(QPalette.ColorRole.Link, QColor(t['accent']))
        p.setColor(QPalette.ColorRole.ToolTipBase, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.ToolTipText, QColor(t['ink']))
        app_or_widget.setPalette(p)
    app_or_widget.setStyleSheet(qss)
    return t


def current_theme():
    """Retourne le nom du thème actif."""
    return getattr(apply_theme_opal, "_current", THEME_DEFAULT)


def get_t():
    """Dict du thème actif (compat panels legacy / gaia_opal_panels)."""
    name = current_theme()
    t = dict(THEMES.get(name, THEMES[THEME_DEFAULT]))
    t.setdefault("dim", t.get("muted", "#5a6a7e"))
    return t


def set_theme(name: str):
    """Change le thème courant (sans appliquer le QSS)."""
    if name in THEMES:
        apply_theme_opal._current = name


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
        self._nodes = {
            "PC":      {"ip": "10.0.0.1", "status": "unknown"},
            "Mini-PC": {"ip": "10.0.0.2", "status": "unknown"},
        }
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(5000)
        # Premier poll immédiat (évite 5s de points gris)
        QTimer.singleShot(0, self._poll)

    def _poll(self):
        """Vérifie la connectivité RJ45 PC ↔ Mini-PC."""
        for name, info in self._nodes.items():
            ip = info["ip"]
            if ip == "10.0.0.1":
                self._nodes[name]["status"] = "online"
            else:
                self._nodes[name]["status"] = "online" if portable_ping(ip, timeout=0.5) else "offline"
        self.update()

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

    def __init__(self, app):
        super().__init__()
        self._app = app
        self.setWindowTitle("Gaia-Opal")
        self.setMinimumSize(900, 600)
        self.resize(1100, 720)

        # Widget central
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # === SIDEBAR ===
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(8, 12, 8, 8)
        sidebar_layout.setSpacing(0)

        # Logo / identité hero
        self.logo = QLabel("Gaia")
        self.logo.setObjectName("brand")
        self.logo.setStyleSheet("font-size:28px; font-weight:700; letter-spacing:1px;")
        sidebar_layout.addWidget(self.logo)
        self.logo_sub = QLabel("Ga-ia · Opal")
        self.logo_sub.setObjectName("title")
        sidebar_layout.addWidget(self.logo_sub)
        self.identity = QLabel("Ga-ia · compagnon local")
        self.identity.setObjectName("muted")
        self.identity.setWordWrap(True)
        sidebar_layout.addWidget(self.identity)
        self.auto_badge = QLabel("Autopilot OFF")
        self.auto_badge.setObjectName("status")
        sidebar_layout.addWidget(self.auto_badge)
        sidebar_layout.addSpacing(8)

        # Bascule Simple ↔ Expert (curseur animé)
        mode_row = QHBoxLayout()
        mode_lbl = QLabel("Interface")
        mode_lbl.setObjectName("muted")
        mode_row.addWidget(mode_lbl)
        self._mode_switch = ModeSwitch(get_ui_mode())
        self._mode_switch.mode_changed.connect(self.set_ui_mode)
        mode_row.addWidget(self._mode_switch, 1, Qt.AlignmentFlag.AlignRight)
        sidebar_layout.addLayout(mode_row)
        sidebar_layout.addSpacing(8)

        # Thème selector
        theme_row = QHBoxLayout()
        self.theme_label = QLabel("Thème:")
        self.theme_label.setObjectName("muted")
        theme_row.addWidget(self.theme_label)
        self.theme_btn = QPushButton(THEME_DEFAULT)
        self.theme_btn.setObjectName("theme")
        self.theme_btn.clicked.connect(self._cycle_theme)
        theme_row.addWidget(self.theme_btn, 1)
        sidebar_layout.addLayout(theme_row)
        sidebar_layout.addSpacing(12)

        # Navigation
        self.nav_buttons = []
        self.all_app_specs = list_apps()
        self.app_specs = list(self.all_app_specs)
        self._nav_widget = QWidget()
        self._nav_layout = QVBoxLayout(self._nav_widget)
        self._nav_layout.setContentsMargins(0, 0, 0, 0)
        self._nav_layout.setSpacing(2)
        sidebar_layout.addWidget(self._nav_widget, 1)

        # Cluster indicator
        sidebar_layout.addSpacing(8)
        self.cluster_indicator = ClusterIndicator()
        sidebar_layout.addWidget(self.cluster_indicator)

        self.sidebar.setLayout(sidebar_layout)

        # === SPLITTER (Main + Preview) ===
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        # === ZONE CENTRALE ===
        self.panels = QStackedWidget()
        self.panels.setObjectName("panels")
        self._create_panels()

        # === COLONNE DROITE (état permanent) ===
        self.status_column = StatusColumn(ping_fn=portable_ping)
        self.preview = self.status_column  # alias compat panels
        self.status_column.module_requested.connect(self._on_status_module_requested)

        self.splitter.addWidget(self.panels)
        self.splitter.addWidget(self.status_column)
        self.splitter.setStretchFactor(0, 4)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([720, StatusColumn.WIDTH])

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.splitter, 1)

        # Barre de statut
        self.statusBar().showMessage("🌱 Gaia-Opal prêt — colonne état active")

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
        """Reconstruit la navigation (groupes en mode expert)."""
        while self._nav_layout.count():
            item = self._nav_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self.nav_buttons.clear()

        mode = get_ui_mode()
        if mode == MODE_NOVICE:
            self._nav_layout.addStretch()
            return

        for group_title, specs in expert_nav_groups():
            sep = QLabel(group_title)
            sep.setObjectName("muted")
            sep.setStyleSheet(
                "font-size:9px; font-weight:700; text-transform:uppercase; "
                "letter-spacing:0.06em; padding:8px 4px 2px; color:#8896a8;"
            )
            self._nav_layout.addWidget(sep)
            for spec in specs:
                idx = panel_index(spec.app_id)
                btn = SidebarButton(spec.icon, spec.title)
                btn.clicked.connect(lambda checked, i=idx: self._switch_panel(i))
                self._nav_layout.addWidget(btn)
                self.nav_buttons.append(btn)
        self._nav_layout.addStretch()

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
        self.sidebar.setVisible(not novice)
        self.status_column.setVisible(not novice)
        if novice:
            self.switch_app_by_id("cube")
            self._expand_novice_layout()
            self.statusBar().showMessage("🌱 Mode simple — parlez à Ga-ia")
            self._verify_novice_ui()
        else:
            self.sidebar.setFixedWidth(200)
            self.status_column.setVisible(True)
            self.status_column.setFixedWidth(StatusColumn.WIDTH)
            self.status_column.setMaximumWidth(StatusColumn.WIDTH)
            self.splitter.setStretchFactor(0, 4)
            self.splitter.setStretchFactor(1, 1)
            self.splitter.setSizes([720, StatusColumn.WIDTH])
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
            "Si vous utilisez Gaia-Opal.exe (MSI), recompilez l'installateur.",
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
        self.panels.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)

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
        self.statusBar().showMessage(f"🎨 Thème: {theme_name}")

    def _apply_widget_theme(self):
        """Réapplique le style aux widgets enfants."""
        t = THEMES.get(current_theme(), THEMES[THEME_DEFAULT])
        self.sidebar.setStyleSheet(f"""
            QFrame#sidebar {{ background:{t['panel']}; border-right:1px solid {t['line']}; }}
            QWidget {{ background:transparent; color:{t['ink']}; }}
        """)
        if hasattr(self.status_column, "apply_theme"):
            self.status_column.apply_theme(t["panel"], t["line"])
        elif hasattr(self.preview, "setStyleSheet"):
            self.preview.setStyleSheet(f"""
                QFrame#status_column {{ background:{t['panel']}; border-left:1px solid {t['line']}; }}
            """)
        self.cluster_indicator.update()

    def _pulse_autopilot(self):
        """Pulse léger du badge Autopilot."""
        try:
            from core import autopilot as ap
            on = ap.is_enabled()
        except Exception:
            on = False
        self._auto_pulse = (self._auto_pulse + 1) % 2
        if on:
            mark = "●" if self._auto_pulse else "○"
            self.auto_badge.setText(f"{mark} Autopilot ON")
            t = THEMES.get(current_theme(), THEMES[THEME_DEFAULT])
            self.auto_badge.setStyleSheet(f"color:{t['green']}; font-size:10px;")
        else:
            self.auto_badge.setText("Autopilot OFF")
            self.auto_badge.setStyleSheet("")

    def _update_status(self):
        """Met à jour la barre de statut (native — pas de :8001)."""
        pc_ok = True
        mini_ok = portable_ping("10.0.0.2", timeout=0.5)
        rj45 = "OK" if pc_ok and mini_ok else "partiel" if pc_ok or mini_ok else "hors-ligne"
        try:
            from core import autopilot as ap
            auto = "AUTO" if ap.is_enabled() else "manuel"
        except Exception:
            auto = "manuel"
        self.statusBar().showMessage(
            f"Native · apps locales  |  RJ45 {rj45}  |  {auto}  |  {current_theme()}"
        )

    def closeEvent(self, ev):
        """Arrêt propre."""
        try:
            cube = self.panels.widget(panel_index("cube"))
            if cube and hasattr(cube, "stop"):
                cube.stop()
        except Exception:
            pass
        try:
            self.cluster_indicator._timer.stop()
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


def _boot_kernel():
    """Amorce Gaia-OS (kernel + ToolRegistry) — sans serveur web :8001."""
    try:
        from kernel import boot_os, get_kernel
        k = get_kernel()
        if k.is_running:
            return k
        root = str(HERE)
        boot_os(root=root, discover=True)
        return get_kernel()
    except Exception as exc:
        print(f"[Gaia-Opal] Boot kernel partiel: {exc}")
        return None


def _shutdown_kernel():
    try:
        from kernel import get_kernel
        k = get_kernel()
        if k and k.is_running:
            k.shutdown()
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

    _boot_kernel()

    app = QApplication(sys.argv)
    app.setApplicationName("Gaia-Opal")
    win = GaiaOpalWindow(app)
    win.show()
    code = app.exec()
    _shutdown_kernel()
    sys.exit(code)


if __name__ == "__main__":
    main()
