"""Gaia-Opal — Interface desktop native pour Gaia-OS (style Hermes Desktop).
Layout 3 Panels : Sidebar + Zone centrale + Preview.
3 thèmes commutable à chaud : Claude Sepia, Gaia Crystal, Ga-ia Violet.
PyQt6 / offline / Trust=0.
"""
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
import bootstrap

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
THEME_DEFAULT = THEME_NAMES[0]  # Claude Sepia par défaut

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
    QLabel#muted {{ color:{t['muted']}; font-size:11px; }}
    QLabel#status {{ color:{t['muted']}; font-size:10px; background:transparent; }}
    QPushButton {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']};
                  border-radius:6px; padding:6px 12px; font-size:12px; }}
    QPushButton:hover {{ background:{t['line']}; border-color:{t['accent']}; }}
    QPushButton#primary {{ background:{t['accent']}; color:{t['bg']}; font-weight:600; border:none; }}
    QPushButton#primary:hover {{ background:{t['accent2']}; }}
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
    """Indicateur de statut des 3 nœuds du cluster."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(24)
        self._nodes = {
            "VM":      {"ip": "10.0.0.10", "status": "unknown"},
            "PC":      {"ip": "10.0.0.1",  "status": "unknown"},
            "Mini-PC": {"ip": "10.0.0.2",  "status": "unknown"},
        }
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(5000)

    def _poll(self):
        """Vérifie la connectivité des nœuds (ping local basique)."""
        # VM = test local + bridge
        # PC = localhost
        # Mini-PC = ping 10.0.0.2
        import subprocess
        for name, info in self._nodes.items():
            ip = info["ip"]
            if ip == "10.0.0.1":
                # PC toujours OK (nous sommes dessus)
                self._nodes[name]["status"] = "online"
            else:
                try:
                    r = subprocess.run(
                        ["ping", "-n", "1", "-w", "500", ip],
                        capture_output=True, timeout=1, text=True
                    )
                    self._nodes[name]["status"] = "online" if r.returncode == 0 else "offline"
                except Exception:
                    self._nodes[name]["status"] = "unknown"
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
        self._content.setText(text)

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

        # Logo
        self.logo = QLabel("🧊 Gaia-Opal")
        self.logo.setObjectName("title")
        sidebar_layout.addWidget(self.logo)
        sidebar_layout.addSpacing(4)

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
        self.nav_items = [
            ("🧊", "Cube",      "Dashboard central"),
            ("💬", "Chat",      "Conversation avec Ga-ia"),
            ("📁", "Fichiers",  "Explorateur de fichiers"),
            ("⚙",  "Terminal",  "Shell intégré"),
            ("📋", "Agenda",    "Planification quotidienne"),
            ("🌐", "Réseau",    "Scan et diagnostic réseau"),
            ("✉",  "Courriel",  "Gestion des emails"),
            ("🧊", "3D",        "Conception STL / CadQuery"),
            ("💭", "Rêves",     "Génération onirique"),
            ("💚", "Santé",     "Diagnostic système"),
            ("🐙", "GitHub",    "Pull requests et issues"),
        ]

        nav_widget = QWidget()
        nav_layout = QVBoxLayout(nav_widget)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(2)

        for i, (icon, name, desc) in enumerate(self.nav_items):
            btn = SidebarButton(icon, name)
            btn.clicked.connect(lambda checked, idx=i: self._switch_panel(idx))
            nav_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        nav_layout.addStretch()
        sidebar_layout.addWidget(nav_widget, 1)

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

        # === PREVIEW PANE ===
        self.preview = PreviewPane()

        self.splitter.addWidget(self.panels)
        self.splitter.addWidget(self.preview)
        self.splitter.setStretchFactor(0, 3)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([600, 220])

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.splitter, 1)

        # Barre de statut
        self.statusBar().showMessage("🌱 Gaia-Opal prêt")

        # Toggle preview
        self._preview_visible = True

        # Thème initial
        self._theme_index = 0
        apply_theme_opal(self._app, THEME_DEFAULT)
        self._apply_widget_theme()

        # Sélectionner le premier panneau
        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)
            self._switch_panel(0)

        # Timer statut
        self._st_timer = QTimer(self)
        self._st_timer.timeout.connect(self._update_status)
        self._st_timer.start(8000)

    def _create_panels(self):
        """Crée les panneaux de modules."""
        panels_classes = {} # index -> widget

        # Cube
        try:
            from ui_cube import CubeHome
            cube_panel = CubeHome()
        except Exception as e:
            cube_panel = PlaceholderPanel("Cube", "🧊", f"Erreur: {e}")

        # Chat (réel)
        try:
            from gaia_chat import GaiaChatPanel
            chat_panel = GaiaChatPanel()
        except Exception as e:
            chat_panel = PlaceholderPanel("Chat", "💬", f"Erreur: {e}")

        # Index des panneaux (correspond aux boutons nav)
        panels = [
            cube_panel,                    # 0: Cube
            chat_panel,                    # 1: Chat
        ]
        # Modules sans intégration => placeholder
        for icon, name, desc in self.nav_items[2:]:
            panels.append(PlaceholderPanel(name, icon, desc))

        for p in panels:
            self.panels.addWidget(p)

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
        self.preview.setStyleSheet(f"""
            QFrame#preview {{ background:{t['panel']}; border-left:1px solid {t['line']}; }}
        """)
        self.cluster_indicator.update()

    def _update_status(self):
        """Met à jour la barre de statut."""
        t = THEMES.get(current_theme(), THEMES[THEME_DEFAULT])
        # Vérifie si le serveur tourne
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_ok = s.connect_ex(('127.0.0.1', 8001)) == 0
        s.close()
        status = "🟢" if server_ok else "🔴"
        self.statusBar().showMessage(
            f"{status} Serveur {':8001' if server_ok else 'hors-ligne'}  |  "
            f"🔗 10.0.0.1 PC  |  10.0.0.10 VM  |  10.0.0.2 Mini-PC  |  "
            f"🎨 {current_theme()}"
        )

    def closeEvent(self, ev):
        """Arrêt propre."""
        try:
            self.cluster_indicator._timer.stop()
        except Exception:
            pass
        try:
            self._st_timer.stop()
        except Exception:
            pass
        ev.accept()

# ====================================================================
# 5) ENTRY POINT
# ====================================================================
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Gaia-Opal")
    win = GaiaOpalWindow(app)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
