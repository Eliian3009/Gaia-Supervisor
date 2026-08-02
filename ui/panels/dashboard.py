"""ui/panels/dashboard.py — DashboardPanel : 4 CRT + 2 Mic VU + ressources live.

Migré depuis gaia_opal.py (refactor arborescence UI). _tick() garde le fallback
safe psutil (sa DLL native crash parfois en EXE PyInstaller -> valeurs simulées).
Les CRT reflètent les caméras RÉELLES détectées via /api/devices (plus de
signal factice alterné). Couleurs : uniquement via le thème.
"""
import random
import threading
from pathlib import Path

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QFont, QPen

from ui.themes import get_t
from ui.panels.base import PanelBase
import gaia_common as gc


class CRTWidget(QFrame):
    """Écran style CRT (scanlines, vignette, texte). Couleurs via thème."""
    def __init__(self, index, parent=None):
        super().__init__(parent)
        self.index = index
        self.setMinimumSize(180, 120)
        self.setFrameShape(QFrame.Shape.Box)
        self._signal = False
        self._label = QLabel(f"CAM {index+1}\n[No Signal]", self)
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self._label, 1)
        self._apply_style()

    def _apply_style(self):
        t = get_t()
        self._label.setStyleSheet(
            f"color:{t['green']}; font-family:'Consolas',monospace; font-size:11px;")

    def refresh_theme(self):
        self._apply_style()

    def set_signal(self, active: bool, name: str = ""):
        self._signal = active
        nm = f" · {name}" if name else ""
        if active:
            self._label.setText(f"CAM {self.index+1}{nm}\n● LIVE")
        else:
            self._label.setText(f"CAM {self.index+1}\n[No Signal]")


class ResourceBar(QFrame):
    """Barre ressource compacte (label + progress linéaire)."""
    def __init__(self, name, theme):
        super().__init__()
        self.name = name
        self.setFixedWidth(150)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(2)
        self.lbl = QLabel(name)
        self.lbl.setObjectName("muted")
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self.lbl)
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(True)
        self.bar.setFormat("%p%")
        self.bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setToolTip(f"Utilisation {name} (live)")
        lay.addWidget(self.bar)
        self.apply_theme(theme)

    def apply_theme(self, theme=None):
        t = theme or get_t()
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid {t['line']};
                border-radius: 6px;
                background: {t['panel2']};
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {t['green']}, stop:1 {t['accent']});
                border-radius: 5px;
            }}
        """)

    def set_value(self, val: float):
        self.bar.setValue(int(val))


class DashboardPanel(PanelBase):
    """Panneau bas-droit : 4 écrans CRT (caméras), 2 micros VU-mètres, ressources système."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.title = QLabel("📊  Dashboard — Supervision Live")
        layout.addWidget(self.title)

        # --- GRID 2x2 : 4 CRT screens ---
        grid = QGridLayout()
        grid.setSpacing(6)
        self.crt_screens = []
        for i in range(4):
            crt = CRTWidget(index=i)
            crt.setToolTip("Caméra — état live")
            self.crt_screens.append(crt)
            row, col = divmod(i, 2)
            grid.addWidget(crt, row, col)
        layout.addLayout(grid, 3)

        # --- 2 Mic VU-meters ---
        mic_row = QHBoxLayout()
        mic_row.setSpacing(12)
        self.mic_bars = []
        for m in range(2):
            vbox = QVBoxLayout()
            lbl = QLabel(f"🎤 Mic {m+1}")
            lbl.setObjectName("muted")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setToolTip("Niveau micro (VU) — live via sounddevice")
            vbox.addWidget(lbl)
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedHeight(80)
            bar.setOrientation(Qt.Orientation.Vertical)
            self.mic_bars.append(bar)
            vbox.addWidget(bar, 1, alignment=Qt.AlignmentFlag.AlignCenter)
            mic_row.addLayout(vbox)
        layout.addLayout(mic_row, 1)

        # --- Ressources système ---
        res_row = QHBoxLayout()
        res_row.setSpacing(8)
        self.cpu_bar = ResourceBar("CPU", get_t())
        self.ram_bar = ResourceBar("RAM", get_t())
        self.gpu_bar = ResourceBar("GPU", get_t())
        self.net_bar = ResourceBar("NET", get_t())
        res_row.addWidget(self.cpu_bar)
        res_row.addWidget(self.ram_bar)
        res_row.addWidget(self.gpu_bar)
        res_row.addWidget(self.net_bar)
        layout.addLayout(res_row)

        self._apply_styles()
        self._cams = []  # caméras réelles détectées via /api/devices

        # Timer rafraîchissement
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)

        # --- Sounddevice mic streams (real VU) ---
        self._mic_streams = []
        self._mic_levels = [0.0, 0.0]
        self._init_mic_streams()

        # Poll caméras réelles (réseau) toutes les 6 s — thread non-bloquant
        self._dev_timer = QTimer(self)
        self._dev_timer.timeout.connect(self._poll_devices)
        self._dev_timer.start(6000)
        self._poll_devices()

        self._tick()

    def _apply_styles(self):
        t = get_t()
        self.title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        for crt in self.crt_screens:
            crt.refresh_theme()
        for bar in self.mic_bars:
            bar.setStyleSheet(f"""
                QProgressBar {{
                    border: 1px solid {t['line']};
                    border-radius: 4px;
                    background: {t['panel2']};
                }}
                QProgressBar::chunk {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 {t['green']}, stop:1 {t['accent']});
                    border-radius: 3px;
                }}
            """)
        for rb in (self.cpu_bar, self.ram_bar, self.gpu_bar, self.net_bar):
            rb.apply_theme(t)

    def refresh_theme(self):
        self._apply_styles()

    def _init_mic_streams(self):
        try:
            import sounddevice as sd
            devices = sd.query_devices()
            input_devices = [i for i, d in enumerate(devices) if d['max_input_channels'] > 0]
            for idx, dev_idx in enumerate(input_devices[:2]):
                def make_callback(mic_idx):
                    def callback(indata, frames, time, status):
                        import numpy as np
                        rms = np.sqrt(np.mean(indata**2))
                        self._mic_levels[mic_idx] = min(1.0, rms * 10)
                    return callback
                stream = sd.InputStream(
                    device=dev_idx,
                    channels=1,
                    samplerate=16000,
                    blocksize=1024,
                    callback=make_callback(idx)
                )
                stream.start()
                self._mic_streams.append(stream)
        except Exception:
            pass  # fallback to random simulation

    def _poll_devices(self):
        """Récupère la liste RÉELLE des caméras via /api/devices (thread)."""
        def _do():
            try:
                import requests
                host = gc.cfg("server_host", "127.0.0.1")
                port = gc.cfg("server_port", 8001)
                r = requests.get(f"http://{host}:{port}/api/devices", timeout=3)
                if r.status_code == 200:
                    cams = r.json().get("cameras", []) or []
                else:
                    cams = []
            except Exception:
                cams = []
            QTimer.singleShot(0, lambda: self._set_cams(cams))
        threading.Thread(target=_do, daemon=True).start()

    def _set_cams(self, cams):
        self._cams = cams
        # Signal réel : LIVE si une caméra est détectée, sinon No Signal
        for i, crt in enumerate(self.crt_screens):
            if i < len(cams):
                crt.set_signal(True, name=cams[i].get("name", f"#{cams[i].get('index', i)}"))
            else:
                crt.set_signal(False)

    def _tick(self):
        # psutil est OPTIONNEL (sa DLL native crash parfois en EXE PyInstaller) -> fallback safe
        try:
            import psutil
            have_psutil = True
        except Exception:
            have_psutil = False
        # CPU
        cpu = psutil.cpu_percent(interval=None) if have_psutil else random.randint(5, 30)
        self.cpu_bar.set_value(cpu)
        # RAM
        ram = psutil.virtual_memory().percent if have_psutil else random.randint(30, 60)
        self.ram_bar.set_value(ram)
        # GPU (fallback si pas de nvidia-smi)
        try:
            import subprocess
            out = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=0.5
            )
            gpu = int(out.stdout.strip()) if out.returncode == 0 else 0
        except Exception:
            gpu = random.randint(0, 5)
        self.gpu_bar.set_value(gpu)
        # NET (octets/s sur interface active)
        if have_psutil:
            net = psutil.net_io_counters()
            if not hasattr(self, '_last_net'):
                self._last_net = (net.bytes_sent, net.bytes_recv)
                self.net_bar.set_value(0)
            else:
                sent = net.bytes_sent - self._last_net[0]
                recv = net.bytes_recv - self._last_net[1]
                self._last_net = (net.bytes_sent, net.bytes_recv)
                total_kb = (sent + recv) / 1024
                self.net_bar.set_value(min(100, total_kb / 10))
        else:
            self.net_bar.set_value(0)
        # Mic VU (REEL via sounddevice)
        for idx, bar in enumerate(self.mic_bars):
            level = self._mic_levels[idx] if idx < len(self._mic_levels) else 0.0
            bar.setValue(int(level * 100))

    def closeEvent(self, ev):
        self._dev_timer.stop()
        for s in self._mic_streams:
            try:
                s.stop()
                s.close()
            except Exception:
                pass
        super().closeEvent(ev)
