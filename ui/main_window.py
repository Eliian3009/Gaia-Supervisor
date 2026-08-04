"""ui/main_window.py — GaiaOpalWindow : layout ActivityBar | SidePanel | Splitter.

.. deprecated:: v1.0.0-opal
   Shell UI remplacé par ``gaia_opal.py`` (21 apps via ``apps/registry.py``).
   Ce module conserve 6 panneaux ``ui/panels/*`` pour référence / tests.
   Voir ``ui/DEPRECATED.md``.

Extraite de gaia_opal.py, refactorisée pour importer les panneaux depuis ui.panels
(plus d'import circulaire vers gaia_opal_panels). IPs/ports via config (norme Gaia).

Branchements vérifiés (norme : chaque élément -> SA fonction primaire) :
  - activity_bar.activated(index) -> _switch_module(index)  (panels alignés sur modules)
  - theme_btn.clicked            -> _cycle_theme            (thème courant réel)
  - sidebar itemClicked          -> _on_side_click          (aperçu + status bar)
  - MonitorStack                 -> poll /api/devices        (caméras/micros réels)
  - _update_status               -> ping nœuds cluster       (état réel)
"""
import warnings

warnings.warn(
    "ui.main_window est déprécié — entry point actif : gaia_opal.GaiaOpalWindow",
    DeprecationWarning,
    stacklevel=2,
)

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QStackedWidget, QSplitter,
    QLabel, QStatusBar
)
from PyQt6.QtCore import Qt, QTimer

import gaia_common as gc
from ui.themes import apply_theme_opal, THEME_NAMES, THEME_DEFAULT
from ui.activity_bar import ActivityBar, ClusterDots
from ui.sidebar import SidePanel
from ui.preview import PreviewPane
from ui.panels.placeholder import PlaceholderPanel
from ui.panels.dashboard import DashboardPanel
from ui.panels.camera import CameraPanel
from ui.panels.files import FilesPanel
from ui.panels.creator3d import Creator3DPanel
from ui.panels.image_gen import ImageGenPanel


class GaiaOpalWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self._app = app
        self.setWindowTitle("Gaia-Opal")
        self.setMinimumSize(900, 600)
        self.resize(1200, 760)

        # Modules groupés par fonctionnalité (ActivityBar affiche les groupes)
        # Simplification 2026-08-02 : 3 groupes seulement — CRÉATION / PERCEPTION / OUTILS
        self.module_groups = [
            ("CRÉATION", [
                ("🧊", "Générateur 3D", "Création et modélisation 3D (Cube)"),
                ("🎨", "Générateur d'image", "Génération d'images (Stable Diffusion)"),
            ]),
            ("PERCEPTION", [
                ("📷", "Caméra",     "Flux MJPEG live + vision"),
                ("📊", "Dashboard",  "Supervision Live — Cam + Mic + Ressources"),
            ]),
            ("OUTILS", [
                ("📁", "Fichiers",   "Raccourcis Gaia-Vault / Models / Memory"),
                ("💬", "Chat",       "Conversation avec Ga-ia"),
            ]),
        ]
        # Liste aplatie (ordre = index ActivityBar)
        self.modules = [(ic, nm, ds) for _, items in self.module_groups for ic, nm, ds in items]

        # Contenu panel par défaut pour chaque module
        self._side_content = {
            "Générateur 3D": ["🧊 Modèles STL", "Designs récents", "Bibliothèque", "Statut cluster"],
            "Chat":     ["💬 Conversations", "Discussion en cours...", "Historique", "Favoris", "Archives"],
            "Dashboard":["📊 4×CRT Live", "🎤 Mic 1·2 VU", "💻 CPU/RAM/GPU/NET", "⚡ Alertes"],
            "Fichiers": ["📁 Projets", "Gaia-Vault/", "Récemment ouverts", "Recherche..."],
            "Caméra":   ["📷 Flux live", "Contrôles", "Snapshots", "Vision IA"],
        }

        # Layout : ActivityBar | SidePanel | Splitter(Main | Preview)
        central = QWidget()
        self.setCentralWidget(central)
        main_row = QHBoxLayout(central)
        main_row.setContentsMargins(0, 0, 0, 0)
        main_row.setSpacing(0)

        # Activity Bar (groupes de fonctionnalités)
        self.activity_bar = ActivityBar(self.module_groups)
        self.activity_bar.activated.connect(self._switch_module)
        self.activity_bar.theme_btn.clicked.connect(self._cycle_theme)

        # Side Panel
        self.side_panel = SidePanel()
        self.side_list = self.side_panel.list
        self.side_title = self.side_panel.title
        self.side_panel.set_bottom_widget(ClusterDots())
        # Branchement sidebar -> aperçu + status bar (plus de branche morte)
        self.side_list.item_activated.connect(self._on_side_click)

        # Main area
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.panels = QStackedWidget()
        self.preview = PreviewPane()
        self.splitter.addWidget(self.panels)
        self.splitter.addWidget(self.preview)
        self.splitter.setStretchFactor(0, 4)
        self.splitter.setStretchFactor(1, 1)
        main_row.addWidget(self.activity_bar)
        main_row.addWidget(self.side_panel)
        main_row.addWidget(self.splitter, 1)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._status_label = QLabel("Prêt")
        self.status_bar.addWidget(self._status_label)

        # Créer les panneaux (ordre aligné sur self.modules)
        self._create_panels()

        # Appliquer thème défaut
        self._current_theme_name = THEME_DEFAULT
        apply_theme_opal(self._app, THEME_DEFAULT)

        # Timer statut
        self._st_timer = QTimer(self)
        self._st_timer.timeout.connect(self._update_status)
        self._st_timer.start(8000)
        self._update_status()

    def _create_panels(self):
        # Panneaux principaux (toujours présents)
        try:
            cube_panel = Creator3DPanel()
        except Exception as e:
            cube_panel = PlaceholderPanel("Générateur 3D", "🧊", f"{e}")

        try:
            image_panel = ImageGenPanel()
        except Exception as e:
            image_panel = PlaceholderPanel("Générateur d'image", "🎨", f"{e}")

        try:
            camera_panel = CameraPanel()
        except Exception as e:
            camera_panel = PlaceholderPanel("Caméra", "📷", f"{e}")

        try:
            dashboard_panel = DashboardPanel()
        except Exception as e:
            dashboard_panel = PlaceholderPanel("Dashboard", "📊", f"{e}")

        try:
            files_panel = FilesPanel()
        except Exception as e:
            files_panel = PlaceholderPanel("Fichiers", "📁", f"{e}")

        try:
            chat_panel = None
            from gaia_chat import GaiaChatPanel
            chat_panel = GaiaChatPanel()
        except Exception as e:
            chat_panel = PlaceholderPanel("Chat", "💬", f"{e}")

        # Ordre aligné sur self.modules (index 0..5)
        # 0 Générateur 3D, 1 Générateur d'image, 2 Caméra, 3 Dashboard, 4 Fichiers, 5 Chat
        panels = [cube_panel, image_panel, camera_panel, dashboard_panel, files_panel, chat_panel]

        # Le reste (placeholders pour modules non encore implémentés)
        for icon, name, desc in self.modules[len(panels):]:
            panels.append(PlaceholderPanel(name, icon, desc))

        for p in panels:
            self.panels.addWidget(p)

    def _switch_module(self, index):
        self.activity_bar.set_active(index)
        self.panels.setCurrentIndex(index)
        self._update_side_panel(index)

    def _update_side_panel(self, index):
        if index < len(self.modules):
            name = self.modules[index][1]
            items = self._side_content.get(name, [])
            self.side_panel.set_items(items)
            self.side_title.setText(name)

    def _on_side_click(self, item):
        # item peut être QListWidgetItem ou str (signal item_activated émet le texte)
        text = item.text() if hasattr(item, 'text') else str(item)
        self._status_label.setText(f"Cliqué: {text}")

    def _cycle_theme(self):
        current = THEME_NAMES.index(self._current_theme_name) if hasattr(self, '_current_theme_name') and self._current_theme_name in THEME_NAMES else 0
        next_idx = (current + 1) % len(THEME_NAMES)
        next_theme = THEME_NAMES[next_idx]
        apply_theme_opal(self._app, next_theme)
        self._current_theme_name = next_theme
        self._status_label.setText(f"Thème: {next_theme}")

    def _update_status(self):
        # Ping nœuds cluster
        try:
            import subprocess
            statuses = []
            for name, ip in [("PC", gc.cfg("node_pc_ip", "10.0.0.1")), ("Mini", gc.cfg("node_minipc_ip", "10.0.0.2"))]:
                r = subprocess.run(["ping", "-n", "1", "-w", "500", ip], capture_output=True, timeout=1)
                statuses.append(f"{name}:{'🟢' if r.returncode == 0 else '🔴'}")
            self._status_label.setText(" | ".join(statuses))
        except Exception:
            self._status_label.setText("Status: erreur")

    def closeEvent(self, ev):
        # Stop timers et threads UI pour ne rien laisser tourner
        try:
            self._st_timer.stop()
        except Exception:
            pass
        # Arreter tout panel offrant un cleanup (camera, dashboard, etc.)
        for i in range(self.panels.count()):
            w = self.panels.widget(i)
            closer = getattr(w, "shutdown", None)
            if closer is not None:
                try:
                    closer()
                except Exception:
                    pass
        # Ne JAMAIS laisser le serveur local / un log ouvert a la fermeture
        try:
            from core.server_life import stop_server
            stop_server()
        except Exception:
            pass
        super().closeEvent(ev)