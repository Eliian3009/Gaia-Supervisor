"""ui/main_window.py — GaiaOpalWindow : layout ActivityBar | SidePanel | Splitter.

Extraite de gaia_opal.py, refactorisée pour importer les panneaux depuis ui.panels
(plus d'import circulaire vers gaia_opal_panels). IPs/ports via config (norme Gaia).

Branchements vérifiés (norme : chaque élément -> SA fonction primaire) :
  - activity_bar.activated(index) -> _switch_module(index)  (panels alignés sur modules)
  - theme_btn.clicked            -> _cycle_theme            (thème courant réel)
  - sidebar itemClicked          -> _on_side_click          (aperçu + status bar)
  - MonitorStack                 -> poll /api/devices        (caméras/micros réels)
  - _update_status               -> ping nœuds cluster       (état réel)
"""
import sys
import socket
from pathlib import Path

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QFrame, QStackedWidget, QSplitter,
    QLabel, QStatusBar
)
from PyQt6.QtCore import Qt, QTimer

import gaia_common as gc
from ui.themes import (
    get_t, set_theme, apply_theme_opal, THEME_NAMES, THEME_DEFAULT
)
from ui.activity_bar import ActivityBar, ClusterDots
from ui.sidebar import SidePanel
from ui.preview import PreviewPane
from ui.panels.base import PanelBase
from ui.panels.placeholder import PlaceholderPanel
from ui.panels.dashboard import DashboardPanel
from ui.panels.agenda import AgendaPanel
from ui.panels.camera import CameraPanel
from ui.panels.voice import VoicePanel
from ui.panels.presence import PresencePanel
from ui.panels.network import NetworkPanel
from ui.panels.files import FilesPanel
from ui.panels.terminal import TerminalPanel


def _node_ips():
    return [gc.cfg("node_pc_ip", "10.0.0.1"), gc.cfg("node_minipc_ip", "10.0.0.2")]


class GaiaOpalWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self._app = app
        self.setWindowTitle("Gaia-Opal")
        self.setMinimumSize(900, 600)
        self.resize(1200, 760)

        # Modules groupés par fonctionnalité (ActivityBar affiche les groupes)
        # Redisposition logique 2026-08-01 : CRÉATION / PERCEPTION / OUTILS /
        # ASSISTANT / DEV — chaque groupe = une vraie famille de fonctions.
        self.module_groups = [
            ("CRÉATION", [
                ("🧊", "Générateur 3D", "Création et modélisation 3D (Cube)"),
                ("🎨", "Générateur d'image", "Génération d'images (Stable Diffusion)"),
            ]),
            ("PERCEPTION", [
                ("📷", "Caméra",     "Flux MJPEG live + vision"),
                ("🎤", "Voix",       "STT + TTS local (M3)"),
                ("👁",  "Présence",   "Détection présence proactive (M7)"),
                ("📊", "Dashboard",  "Supervision Live — CRT + Mic + Ressources"),
            ]),
            ("OUTILS", [
                ("📁", "Fichiers",   "Explorateur de fichiers"),
                ("🌐", "Réseau",     "Scan et diagnostic réseau"),
                ("📋", "Agenda",     "Planification quotidienne"),
                ("⚙",  "Terminal",   "Shell intégré"),
            ]),
            ("ASSISTANT", [
                ("💬", "Chat",       "Conversation avec Ga-ia"),
                ("💚", "Santé",      "Diagnostic système"),
            ]),
            ("DEV", [
                ("🐙", "GitHub",     "Pull requests et issues"),
                ("💭", "Rêves",      "Génération onirique"),
            ]),
        ]
        # Liste aplatie (ordre = index ActivityBar)
        self.modules = [(ic, nm, ds) for _, items in self.module_groups for ic, nm, ds in items]

        # Contenu panel par défaut pour chaque module
        self._side_content = {
            "Générateur 3D": ["🧊 Modèles STL", "Designs récents", "Bibliothèque", "Statut cluster"],
            "Chat":     ["💬 Conversations", "Discussion en cours...", "Historique",
                         "Favoris", "Archives"],
            "Dashboard":["📊 4×CRT Live", "🎤 Mic 1·2 VU", "💻 CPU/RAM/GPU/NET", "⚡ Alertes"],
            "Fichiers": ["📁 Projets", "Gaia-Vault/", "Récemment ouverts",
                         "Recherche..."],
            "Agenda":   ["📋 Aujourd'hui", "Cette semaine", "Échéances"],
            "Réseau":   ["🌐 Scan réseau", "Interfaces", "Nœuds", "Logs connexions"],
            "Caméra":   ["📷 Flux live", "Contrôles", "Snapshots", "Vision IA"],
            "Voix":     ["🎤 Écoute", "Transcript", "Réponse Gaia", "TTS direct"],
            "Présence": ["👁 Statut", "Journal", "Alertes ntfy", "Config"],
            "Terminal": ["⚙ Sessions", "Historique", "Scripts"],
            "GitHub":   ["🐙 Pull requests", "Issues", "Dépôts"],
            "Santé":    ["💚 Diagnostic", "Processus", "Ressources", "Serveurs"],
            "Rêves":    ["💭 Générés", "Favoris", "Prompt Gallery"],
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
        self.splitter.setStretchFactor(0, 3)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([900, 240])
        self._preview_visible = True

        # Assemble
        main_row.addWidget(self.activity_bar)
        main_row.addWidget(self.side_panel)
        main_row.addWidget(self.splitter, 1)

        # Status bar
        self.statusBar().showMessage("🌱 Gaia-Opal prêt")

        # Créer les panneaux
        self._create_panels()
        self._current_module = 0

        # Overlay permanent : ressources (haut) + 4 CRT + 2 MIC (bas) - bas-droite
        from ui.widgets.crt import MonitorStack
        self._crt_overlay = MonitorStack(self)
        self._crt_overlay.setFixedSize(360, 440)
        self._crt_overlay.raise_()
        self._position_crt_overlay()
        # Le MonitorStack poll /api/devices lui-même (signal/mics réels) :
        # plus aucune donnée de démo factice injectée ici.

        # Thème initial
        apply_theme_opal(self._app, THEME_DEFAULT)
        self.side_panel.apply_theme()

        # Sélection premier module
        self.activity_bar.set_active(0)
        self._switch_module(0)

        # Timer statut
        self._st_timer = QTimer(self)
        self._st_timer.timeout.connect(self._update_status)
        self._st_timer.start(8000)

    def _create_panels(self):
        # Panneaux principaux (toujours présents)
        try:
            from ui.panels.creator3d import Creator3DPanel
            cube_panel = Creator3DPanel()
        except Exception as e:
            cube_panel = PlaceholderPanel("Générateur 3D", "🧊", f"{e}")

        try:
            from gaia_chat import GaiaChatPanel
            chat_panel = GaiaChatPanel()
        except Exception as e:
            chat_panel = PlaceholderPanel("Chat", "💬", f"{e}")

        # ATTENTION : l'ordre de ce tableau DOIT correspondre à l'ordre des
        # modules aplatis (modules[0..9] = Générateur 3D, Chat, Caméra, Voix,
        # Présence, Dashboard, Fichiers, Réseau, Agenda, Terminal).
        # Un décalage ici afficherait le mauvais panneau au clic (bug corrigé).
        try:
            camera_panel = CameraPanel()
        except Exception as e:
            camera_panel = PlaceholderPanel("Caméra", "📷", f"{e}")

        try:
            voice_panel = VoicePanel()
        except Exception as e:
            voice_panel = PlaceholderPanel("Voix", "🎤", f"{e}")

        try:
            presence_panel = PresencePanel()
        except Exception as e:
            presence_panel = PlaceholderPanel("Présence", "👁", f"{e}")

        try:
            dashboard_panel = DashboardPanel()
        except Exception as e:
            dashboard_panel = PlaceholderPanel("Dashboard", "📊", f"{e}")

        try:
            files_panel = FilesPanel()
        except Exception as e:
            files_panel = PlaceholderPanel("Fichiers", "📁", f"{e}")

        try:
            network_panel = NetworkPanel()
        except Exception as e:
            network_panel = PlaceholderPanel("Réseau", "🌐", f"{e}")

        try:
            agenda_panel = AgendaPanel()
        except Exception as e:
            agenda_panel = PlaceholderPanel("Agenda", "📋", f"{e}")

        try:
            terminal_panel = TerminalPanel()
        except Exception as e:
            terminal_panel = PlaceholderPanel("Terminal", "⚙", f"{e}")

        # Ordre aligné sur self.modules (index 0..13, redisposition logique) :
        # 0 Générateur 3D, 1 Générateur d'image, 2 Caméra, 3 Voix, 4 Présence,
        # 5 Dashboard, 6 Fichiers, 7 Réseau, 8 Agenda, 9 Terminal, 10 Chat,
        # 11 Santé, 12 GitHub, 13 Rêves.
        # ATTENTION : tout décalage affiche le mauvais panneau au clic (bug
        # historique « Caméra → Dashboard »). Vérifier modules[] == panels[].
        # Générateur d'image (SD local) — index 1
        try:
            from ui.panels.image_gen import ImageGenPanel
            image_panel = ImageGenPanel()
        except Exception as e:
            image_panel = PlaceholderPanel("Générateur d'image", "🎨", f"{e}")
        panels = [cube_panel, image_panel, camera_panel, voice_panel,
                  presence_panel, dashboard_panel, files_panel,
                  network_panel, agenda_panel, terminal_panel, chat_panel]
        # Le reste (Santé, GitHub, Rêves) = placeholders (index 11..13)
        for icon, name, desc in self.modules[len(panels):]:
            panels.append(PlaceholderPanel(name, icon, desc))

        for p in panels:
            self.panels.addWidget(p)

    def _switch_module(self, index):
        self._current_module = index
        self.activity_bar.set_active(index)
        self.panels.setCurrentIndex(index)

        icon, name, desc = self.modules[index]
        self.side_title.setText(f"{icon}  {name}")
        content = self._side_content.get(name, [desc])
        self.side_list.set_items(content)
        self.statusBar().showMessage(f"📂 {name} — {desc}")
        self.preview.show_content(name, kind="module")

    def _on_side_click(self, text):
        """Clic sur une entrée de la sidebar -> aperçu + status bar."""
        self.preview.show_content(text)
        self.statusBar().showMessage(f"🔎 {text}")

    def _cycle_theme(self):
        names = THEME_NAMES
        # Lire le theme COURANT depuis get_t() (etat reel), pas _current_theme_name
        # (importe par valeur -> fige au boot, cycle inoperant)
        cur = get_t().get("name", THEME_DEFAULT)
        idx = (names.index(cur) + 1) % len(names) if cur in names else 0
        set_theme(names[idx])
        apply_theme_opal(self._app, names[idx])
        self.side_panel.apply_theme()
        self.activity_bar.theme_btn.setToolTip(f"🎨 {names[idx]}")
        # Rafraîchir les panels qui figent des couleurs locales
        for i in range(self.panels.count()):
            p = self.panels.widget(i)
            if hasattr(p, "refresh_theme"):
                try:
                    p.refresh_theme()
                except Exception:
                    pass
        if hasattr(self, "_crt_overlay"):
            self._crt_overlay.refresh_theme()
        self.statusBar().showMessage(f"🎨 Thème: {names[idx]}")
        # Rafraîchir la side list
        self._switch_module(self._current_module)

    def _update_status(self):
        t = get_t()
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        online = 0
        for ip in _node_ips():
            try:
                s.connect((ip, gc.cfg("server_port", 8001)))
                online += 1
            except Exception:
                pass
        s.close()
        self.statusBar().showMessage(
            f"🌱 Gaia-Opal | Cluster: {online}/2 nœuds | {socket.gethostname()} | {t['name']}"
        )

    def _position_crt_overlay(self):
        """Positionne l'overlay CRT en bas-droite (au-dessus de la PreviewPane)."""
        if not hasattr(self, "_crt_overlay"):
            return
        w, h = self._crt_overlay.width(), self._crt_overlay.height()
        margin = 12
        x = self.width() - w - margin
        y = self.height() - h - margin - self.statusBar().height()
        self._crt_overlay.move(x, y)
        self._crt_overlay.raise_()

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._position_crt_overlay()


def main():
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    apply_theme_opal(app, THEME_DEFAULT)
    win = GaiaOpalWindow(app)
    win.show()
    sys.exit(app.exec())
