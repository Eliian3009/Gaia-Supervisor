"""ui/panels/dashboard.py — DashboardPanel : 4 CRT + 2 Mic VU + ressources live.

Migré depuis gaia_opal.py (refactor arborescence UI). _tick() garde le fallback
safe psutil (sa DLL native crash parfois en EXE PyInstaller -> valeurs simulées).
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


class CRTWidget(QFrame):
    """Écran style CRT (scanlines, vignette, texte)."""
    def __init__(self, index, parent=None):
        super().__init__(parent)
        self.index = index
        self.setMinimumSize(180, 120)
        self.setFrameShape(QFrame.Shape.Box)
        self._signal = False
        self._label = QLabel(f"CAM {index+1}\n[No Signal]", self)
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setStyleSheet("color:#5fd38a; font-family:'Consolas',monospace; font-size:11px;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self._label, 1)

    def set_signal(self, active: bool):
        self._signal = active
        if active:
            self._label.setText(f"CAM {self.index+1}\n● LIVE")
        else:
            self._label.setText(f"CAM {self.index+1}\n[No Signal]")


class ResourceBar(QFrame):
    """Barre ressource compacte (label + progress linéaire)."""
    def __init__(self, name, theme):
        super().__init__()
        self.name = name
        self.theme = theme
        self.setFixedWidth(140)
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
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid {theme['line']};
                border-radius: 6px;
                background: {theme['panel2']};
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {theme['green']}, stop:1 {theme['accent']});
                border-radius: 5px;
            }}
        """)
        lay.addWidget(self.bar)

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

        t = get_t()
        title = QLabel("📊  Dashboard — Supervision Live")
        title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        layout.addWidget(title)

        # --- GRID 2x2 : 4 CRT screens ---
        grid = QGridLayout()
        grid.setSpacing(6)
        self.crt_screens = []
        for i in range(4):
            crt = CRTWidget(index=i)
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
            vbox.addWidget(lbl)
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedHeight(80)
            bar.setOrientation(Qt.Orientation.Vertical)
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
            self.mic_bars.append(bar)
            vbox.addWidget(bar, 1, alignment=Qt.AlignmentFlag.AlignCenter)
            mic_row.addLayout(vbox)
        layout.addLayout(mic_row, 1)

        # --- Ressources système ---
        res_row = QHBoxLayout()
        res_row.setSpacing(8)
        self.cpu_bar = ResourceBar("CPU", t)
        self.ram_bar = ResourceBar("RAM", t)
        self.gpu_bar = ResourceBar("GPU", t)
        self.net_bar = ResourceBar("NET", t)
        res_row.addWidget(self.cpu_bar)
        res_row.addWidget(self.ram_bar)
        res_row.addWidget(self.gpu_bar)
        res_row.addWidget(self.net_bar)
        layout.addLayout(res_row)

        # Timer rafraîchissement
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)

        # --- Sounddevice mic streams (real VU) ---
        self._mic_streams = []
        self._mic_levels = [0.0, 0.0]
        self._init_mic_streams()

        self._tick()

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
        # CRT screens — cycle demo
        for i, crt in enumerate(self.crt_screens):
            crt.set_signal(i % 2 == 0)

    def closeEvent(self, ev):
        for s in self._mic_streams:
            try:
                s.stop()
                s.close()
            except Exception:
                pass
        super().closeEvent(ev)
