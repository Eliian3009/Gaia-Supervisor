"""ui/activity_bar.py — ActivityBar (barre verticale gauche) + ClusterDots.

Extraits de gaia_opal.py. ActivityBar émet `activated(index)` au clic.
Les couleurs des labels de groupe / séparateurs vivent dans ui/themes.py
(objectName group_label / group_sep) — aucun hex hardcodé ici.
"""
import subprocess
import threading
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QPushButton, QWidget, QLabel
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter

from ui.themes import get_t


class ClusterDots(QWidget):
    """3 points de statut des nœuds, compact.

    Les pings sont lancés dans un thread (ne bloque jamais l'UI) ;
    le dessin lit les couleurs du thème courant à chaque paintEvent.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(26)
        self.setToolTip("État des nœuds du cluster (PC / Mini-PC)")
        # Nœuds via config (norme Gaia : pas d'IP en dur)
        import gaia_common as gc
        pc = gc.cfg("node_pc_ip", "10.0.0.1")
        mini = gc.cfg("node_minipc_ip", "10.0.0.2")
        self._nodes = {
            "PC":      {"ip": pc,      "status": "unknown"},
            "Mini-PC": {"ip": mini,    "status": "unknown"},
        }
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(8000)
        self._poll()

    def _poll(self):
        def _do():
            for name, info in self._nodes.items():
                ip = info["ip"]
                try:
                    r = subprocess.run(["ping", "-n", "1", "-w", "500", ip],
                                       capture_output=True, encoding="utf-8", errors="replace", timeout=1, text=False)
                    status = "online" if r.returncode == 0 else "offline"
                except Exception:
                    status = "unknown"
                QTimer.singleShot(0, lambda n=name, s=status: self._set(n, s))
        threading.Thread(target=_do, daemon=True).start()

    def _set(self, name, status):
        if name in self._nodes:
            self._nodes[name]["status"] = status
            self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = get_t()
        x = 2
        for name, info in self._nodes.items():
            st = info["status"]
            color = (QColor(t["green"]) if st == "online"
                     else QColor(t["red"]) if st == "offline"
                     else QColor(t["dim"]))
            p.setBrush(color)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(x, 8, 9, 9)
            p.setPen(QColor(t["dim"]))
            p.setFont(QFont("Segoe UI", 7))
            p.drawText(x - 2, 19, 12, 8, Qt.AlignmentFlag.AlignCenter, name[:3])
            x += 42
        p.end()


class ActivityBar(QFrame):
    """Barre d'activité verticale (VS Code style), avec groupes de fonctionnalités.

    `groups` = [(label_groupe, [(icon, name, desc), ...]), ...]
    Les items sont aplatis en interne ; `activated(index)` émet l'index linéaire
    (0..N-1 sur tous les items, groupes exclus).
    """
    activated = pyqtSignal(int)

    def __init__(self, groups, parent=None):
        super().__init__(parent)
        self.setObjectName("activitybar")
        self.setFixedWidth(80)  # Plus large pour labels complets
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 10, 6, 10)
        layout.setSpacing(8)

        self._btns = []
        self._flat = []  # (icon, name, desc) aplati
        for label, items in groups:
            # Label de groupe (stylé par le thème via objectName group_label)
            glabel = QLabel(label)
            glabel.setObjectName("group_label")
            glabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
            glabel.setWordWrap(True)
            layout.addWidget(glabel)
            
            for icon, name, desc in items:
                idx = len(self._flat)
                self._flat.append((icon, name, desc))
                btn = QPushButton(icon)
                btn.setObjectName("bar_btn")
                btn.setToolTip(f"{name}\n{desc}")
                btn.setCheckable(True)
                btn.setFixedSize(48, 48)
                btn.clicked.connect(lambda checked, i=idx: self._activate(i))
                layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)
                self._btns.append(btn)
            
            # Séparateur visuel entre groupes (plus marqué)
            sep = QFrame()
            sep.setObjectName("group_sep")
            sep.setFrameShape(QFrame.Shape.HLine)
            sep.setFixedHeight(2)
            layout.addWidget(sep)

        layout.addStretch()

        # Theme toggle en bas
        self.theme_btn = QPushButton("🎨")
        self.theme_btn.setObjectName("bar_btn")
        self.theme_btn.setToolTip("Changer le thème")
        self.theme_btn.setCheckable(False)
        self.theme_btn.setFixedSize(48, 48)
        layout.addWidget(self.theme_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

    def _activate(self, index):
        self.activated.emit(index)

    def set_active(self, index):
        for i, btn in enumerate(self._btns):
            btn.setChecked(i == index)

    def flat_items(self):
        """Retourne la liste aplatie (icon, name, desc) dans l'ordre des index."""
        return self._flat
