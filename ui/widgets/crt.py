"""ui/widgets/crt.py — MonitorStack : état (haut) + caméras/micros détectés (bas).

Overlay permanent bas-droite.
- HAUT : état des nœuds (PC / Mini-PC) + serveur local (poll IPs via config).
- BAS  : caméras détectées (CRT style) + micros détectés (barres VU),
         remplis depuis devices.list_cameras() / devices.list_microphones()
         (fallback : 1 CRT/mic marqué [NON DÉTECTÉ] si modules absents).

100% offline. PyQt importe lazy pour ne pas casser le bundle EXE.
"""
import subprocess
from PyQt6.QtWidgets import (
    QFrame, QGridLayout, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QWidget
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen, QRadialGradient, QBrush, QFont

from ui.themes import get_t
import gaia_common as gc


class CRTWidget(QFrame):
    """Écran style CRT usé 70/80 (phosphore ambré, brun rouille, scanlines)."""
    PHOSPHOR = "#8a5a28"   # ambre phosphore fané
    PHOSPHOR_HI = "#c8762e"
    PLASTIC = "#5a3a1e"    # brun rouille
    OFF_BG = "#1a0f06"

    def __init__(self, index, parent=None):
        super().__init__(parent)
        self.index = index
        self.setMinimumSize(150, 100)
        self.setFrameShape(QFrame.Shape.Box)
        self._signal = False
        self._flicker = 0.80
        self._label = QLabel(f"CAM {index+1}\n[NO SIGNAL]", self)
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setStyleSheet(
            "color:#c8762e; font-family:'Consolas',monospace; font-size:10px;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(3, 3, 3, 3)
        lay.addWidget(self._label, 1)
        self._ft = QTimer(self)
        self._ft.timeout.connect(self._tick_flicker)
        self._ft.start(140)

    def _tick_flicker(self):
        import random
        self._flicker = 0.62 + random.random() * 0.3
        self.update()

    def set_signal(self, active: bool, name: str = ""):
        self._signal = active
        nm = f" · {name}" if name else ""
        txt = f"CAM {self.index+1}{nm}\n● LIVE" if active else f"CAM {self.index+1}\n[NO SIGNAL]"
        self._label.setText(txt)

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        # fond phosphore éteint (usé)
        p.fillRect(rect, QColor(self.OFF_BG) if not self._signal else QColor("#2a1606"))
        from PyQt6.QtGui import QRadialGradient
        # signature (cx, cy, radius) : pas de QPointF (indisponible dans l'EXE bundle)
        grad = QRadialGradient(rect.center().x(), rect.center().y(), rect.width() * 0.75)
        c = QColor(self.PHOSPHOR_HI) if self._signal else QColor("#3a2410")
        grad.setColorAt(0, c)
        grad.setColorAt(1, QColor("transparent"))
        p.setBrush(QBrush(grad))
        p.setOpacity(0.16 * self._flicker)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(rect)
        p.setOpacity(1.0)
        # scanlines marquées (usé)
        p.setPen(QPen(QColor(0, 0, 0, 95), 1))
        y = 0
        while y < rect.height():
            p.drawLine(0, y, rect.width(), y)
            y += 3
        # tache de brûlure (coin bas-droite, style CRT vieux)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 40))
        p.drawEllipse(rect.width() - 22, rect.height() - 18, 20, 16)
        # bordure plastique jauni
        p.setPen(QPen(QColor(self.PLASTIC), 2))
        p.drawRect(rect.adjusted(1, 1, -1, -1))
        p.end()
        super().paintEvent(ev)


class _NodeDot(QWidget):
    """Pastille d'état d'un nœud (couleur + label)."""
    def __init__(self, name, parent=None):
        super().__init__(parent)
        self._name = name
        self._status = "unknown"
        self.setFixedSize(54, 26)

    def set_status(self, status):
        self._status = status
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = get_t()
        st = self._status
        color = (QColor(t["green"]) if st == "online"
                 else QColor(t["red"]) if st == "offline"
                 else QColor(t["dim"]))
        p.setBrush(color)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(2, 8, 10, 10)
        p.setPen(QColor(t["ink"]))
        p.setFont(QFont("Segoe UI", 7))
        p.drawText(16, 9, 36, 9, Qt.AlignmentFlag.AlignLeft, self._name[:4])
        p.end()


class MonitorStack(QFrame):
    """Overlay permanent bas-droite : ÉTAT (haut) + CAMÉRAS/MICROS (bas)."""

    PHOS = "#c8762e"  # ambre phosphore fane
    PLAS = "#5a3a1e"  # brun rouille

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("monitorstack")
        self.setStyleSheet("QFrame#monitorstack { background:rgba(26,15,6,0.92); "
                           "border:2px inset #4a2e16; border-radius:6px; }")
        t = get_t()
        self._t = t
        PHOS = self.PHOS
        PLAS = self.PLAS
        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.setContentsMargins(8, 8, 8, 8)

        # ===== HAUT : ÉTAT =====
        state_title = QLabel("ÉTAT")
        state_title.setStyleSheet(f"color:{PHOS}; font-family:'Consolas',monospace; "
                                  f"font-size:9px; font-weight:bold; letter-spacing:1px;")
        layout.addWidget(state_title)

        # Nœuds (PC / Mini-PC) + Serveur local
        self._nodes = {
            "PC":      gc.cfg("node_pc_ip", "10.0.0.1"),
            "Mini":    gc.cfg("node_minipc_ip", "10.0.0.2"),
            "Srv":     gc.cfg("server_host", "127.0.0.1"),
        }
        dot_row = QHBoxLayout()
        dot_row.setSpacing(4)
        self._dots = {}
        for nm in self._nodes:
            dot = _NodeDot(nm)
            self._dots[nm] = dot
            dot_row.addWidget(dot)
        dot_row.addStretch()
        layout.addLayout(dot_row)

        # Texte statut serveur
        self._state_lbl = QLabel("Serveur: ...")
        self._state_lbl.setStyleSheet(f"color:{self._t['muted']}; font-size:8px; "
                                      f"font-family:'Consolas',monospace;")
        layout.addWidget(self._state_lbl)

        # ===== BAS : CAMÉRAS + MICROS =====
        peri_title = QLabel("PÉRIPHÉRIQUES")
        peri_title.setStyleSheet(f"color:{PHOS}; font-family:'Consolas',monospace; "
                                 f"font-size:9px; font-weight:bold; letter-spacing:1px;")
        layout.addWidget(peri_title)

        self._grid = QGridLayout()
        self._grid.setSpacing(4)
        layout.addLayout(self._grid, 1)

        self.mic_row = QHBoxLayout()
        self.mic_row.setSpacing(8)
        layout.addLayout(self.mic_row)

        # Listes dynamiques
        self.crt_screens = []
        self.mic_bars = []

        # Timer : poll état nœuds + détection périphériques
        self._det_timer = QTimer(self)
        self._det_timer.timeout.connect(self._poll_nodes)
        self._det_timer.start(6000)
        self._poll_nodes()
        self._detect_devices()

    # ---- détection périphériques réels (via serveur /api/devices) ----
    def _detect_devices(self):
        cams = []
        mics = []
        try:
            import requests
            host = gc.cfg("server_host", "127.0.0.1")
            port = gc.cfg("server_port", 8001)
            r = requests.get(f"http://{host}:{port}/api/devices", timeout=3)
            if r.status_code == 200:
                data = r.json()
                cams = data.get("cameras", []) or []
                mics = data.get("micros", []) or []
        except Exception:
            cams, mics = [], []

        # Caméras -> CRT
        for w in self.crt_screens:
            self._grid.removeWidget(w)
            w.deleteLater()
        self.crt_screens = []
        if cams:
            for i, c in enumerate(cams):
                crt = CRTWidget(index=i)
                self.crt_screens.append(crt)
                r, col = divmod(i, 2)
                self._grid.addWidget(crt, r, col)
        else:
            crt = CRTWidget(index=0)
            crt._label.setText("CAM\n[NON DÉTECTÉE]")
            self.crt_screens.append(crt)
            self._grid.addWidget(crt, 0, 0)

        # Micros -> barres VU
        for w in self.mic_bars:
            self.mic_row.removeWidget(w)
            w.deleteLater()
        self.mic_bars = []
        t = self._t
        if mics:
            for m in range(len(mics)):
                vbox = QVBoxLayout()
                lbl = QLabel(f"MIC {m+1}")
                lbl.setStyleSheet(f"color:{self.PHOS}; font-family:'Consolas',monospace; font-size:9px;")
                lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                vbox.addWidget(lbl)
                bar = QProgressBar()
                bar.setRange(0, 100); bar.setValue(0); bar.setTextVisible(False)
                bar.setFixedHeight(50); bar.setOrientation(Qt.Orientation.Vertical)
                bar.setStyleSheet(f"""
                    QProgressBar {{ border:2px inset {self.PLAS}; border-radius:2px; background:#0d0f08; }}
                    QProgressBar::chunk {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                        stop:0 {self.PHOS}, stop:1 {t['accent']}); border-radius:1px; }}
                """)
                self.mic_bars.append(bar)
                vbox.addWidget(bar, 1, alignment=Qt.AlignmentFlag.AlignCenter)
                self.mic_row.addLayout(vbox)
        else:
            vbox = QVBoxLayout()
            lbl = QLabel("MIC\n[NON]")
            lbl.setStyleSheet(f"color:{self._t['dim']}; font-family:'Consolas',monospace; font-size:9px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vbox.addWidget(lbl)
            bar = QProgressBar()
            bar.setRange(0, 100); bar.setValue(0); bar.setTextVisible(False)
            bar.setFixedHeight(50); bar.setOrientation(Qt.Orientation.Vertical)
            bar.setStyleSheet(f"border:2px inset {self.PLAS}; border-radius:2px; background:#0d0f08;")
            self.mic_bars.append(bar)
            vbox.addWidget(bar, 1, alignment=Qt.AlignmentFlag.AlignCenter)
            self.mic_row.addLayout(vbox)

    # ---- poll état nœuds ----
    def _poll_nodes(self):
        for nm, ip in self._nodes.items():
            try:
                r = subprocess.run(["ping", "-n", "1", "-w", "400", ip],
                                   capture_output=True, timeout=1)
                self._dots[nm].set_status("online" if r.returncode == 0 else "offline")
            except Exception:
                self._dots[nm].set_status("unknown")
        # Serveur local : test port
        host = gc.cfg("server_host", "127.0.0.1")
        port = gc.cfg("server_port", 8001)
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.4)
        up = False
        try:
            s.connect((host, port))
            up = True
        except Exception:
            pass
        s.close()
        self._state_lbl.setText(f"Serveur {host}:{port} : {'● UP' if up else '○ DOWN'}")
        self._state_lbl.setStyleSheet(
            f"color:{(self._t['green'] if up else self._t['red'])}; "
            f"font-size:8px; font-family:'Consolas',monospace;")

    # ---- API publique (compat main_window) ----
    def set_signals(self, states):
        for crt, s in zip(self.crt_screens, states):
            crt.set_signal(s)

    def set_mic_levels(self, levels):
        for bar, lvl in zip(self.mic_bars, levels):
            bar.setValue(int(lvl))

    def set_res_levels(self, levels):
        # conservé pour compat ; non affiché par défaut (état prend la place)
        pass

    def refresh_devices(self):
        self._detect_devices()
