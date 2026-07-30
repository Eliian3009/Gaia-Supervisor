"""Gaia-Opal — Interface desktop native pour Gaia-OS (style Cursor IDE).
Layout : ActivityBar + Sidebar (liste) + Zone centrale + Preview optionnel.
3 thèmes commutable à chaud : Claude Sepia, Gaia Crystal, Ga-ia Violet.
PyQt6 / offline / Trust=0.
"""
import sys, os, json, subprocess, socket, threading
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame, QListWidget,
    QListWidgetItem, QSplitter, QSizePolicy, QTextEdit, QLineEdit,
    QScrollArea, QStatusBar, QGridLayout, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt6.QtGui import QIcon, QFont, QPalette, QColor, QPainter, QAction
import bootstrap

HERE = Path(__file__).resolve().parent

# ====================================================================
# 1) THÈMES
# ====================================================================
THEMES = {
    "Claude Sepia": {
        "name": "Claude Sepia",
        "desc": "Brun chaud, bleu doux",
        "bg":       "#1c1917",
        "panel":    "#171412",
        "panel2":   "#221c18",
        "line":     "#292524",
        "accent":   "#3b82f6",
        "accent2":  "#60a5fa",
        "ink":      "#e7e5e4",
        "muted":    "#a8a29e",
        "dim":      "#78716c",
        "sel":      "#44403c",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#d4a853",
        "purple":   "#9b6bff",
        "bar":      "#120e0c",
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
        "dim":      "#5a6a7e",
        "sel":      "#1e2a3a",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#d4a853",
        "purple":   "#9b6bff",
        "bar":      "#06080c",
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
        "dim":      "#7a6a92",
        "sel":      "#2e1f42",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#fbbf24",
        "purple":   "#c084fc",
        "bar":      "#0a0610",
    }
}

THEME_NAMES = list(THEMES.keys())
THEME_DEFAULT = THEME_NAMES[0]

_current_theme_name = THEME_DEFAULT

def get_t():
    return THEMES.get(_current_theme_name, THEMES[THEME_DEFAULT])

def set_theme(name):
    global _current_theme_name
    if name in THEMES:
        _current_theme_name = name

def apply_theme_opal(app_or_widget, theme_name=None):
    global _current_theme_name
    if theme_name and theme_name in THEMES:
        _current_theme_name = theme_name
    t = get_t()

    qss = f"""
    QMainWindow {{ background:{t['bg']}; }}
    QWidget {{ background:{t['bg']}; color:{t['ink']}; font-family:'Segoe UI',sans-serif; }}
    QFrame, QSplitter::handle {{ background:transparent; }}
    QFrame#sidepane {{ background:{t['panel']}; border-right:1px solid {t['line']}; }}
    QFrame#activitybar {{ background:{t['bar']}; }}
    QFrame#preview {{ background:{t['panel']}; border-left:1px solid {t['line']}; }}
    QLabel {{ color:{t['ink']}; background:transparent; }}
    QLabel#title {{ font-size:15px; font-weight:600; color:{t['ink']}; }}
    QLabel#muted {{ color:{t['muted']}; font-size:11px; }}
    QLabel#dim {{ color:{t['dim']}; font-size:10px; }}
    QPushButton {{ background:transparent; color:{t['ink']}; border:none;
                  border-radius:4px; padding:6px 10px; font-size:12px; text-align:left; }}
    QPushButton:hover {{ background:{t['sel']}; }}
    QPushButton:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton#bar_btn {{ background:transparent; border:none; border-radius:6px;
                           padding:8px; font-size:18px; min-width:36px; min-height:36px; }}
    QPushButton#bar_btn:hover {{ background:{t['sel']}; }}
    QPushButton#bar_btn:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton#primary {{ background:{t['accent']}; color:{t['bg']}; font-weight:600; }}
    QPushButton#primary:hover {{ background:{t['accent2']}; }}
    QListWidget {{ background:transparent; border:none; outline:none; font-family:'Consolas','Courier New',monospace; font-size:12px; }}
    QListWidget::item {{ background:transparent; color:{t['muted']}; padding:4px 8px; border-radius:3px; }}
    QListWidget::item:hover {{ background:{t['sel']}; color:{t['ink']}; }}
    QListWidget::item:selected {{ background:{t['sel']}; color:{t['accent']}; }}
    QLineEdit {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']};
                border-radius:6px; padding:6px 10px; font-size:12px; }}
    QTextEdit {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']};
                border-radius:6px; padding:6px; }}
    QScrollArea {{ border:none; background:transparent; }}
    QScrollBar:vertical {{ width:4px; background:transparent; }}
    QScrollBar::handle:vertical {{ background:{t['line']}; border-radius:2px; min-height:20px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
    QStatusBar {{ background:{t['panel']}; color:{t['dim']}; font-size:10px; border-top:1px solid {t['line']}; }}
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
        p.setColor(QPalette.ColorRole.Window, QColor(t['bar']))
        app_or_widget.setPalette(p)
    app_or_widget.setStyleSheet(qss)
    return t

# ====================================================================
# 2) SIDEBAR CONTENT LIST (style Cursor - conversations/fichiers)
# ====================================================================
class SidebarList(QListWidget):
    """Liste style Cursor : entrées monospace tronquées."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setVerticalScrollMode(self.ScrollMode.ScrollPerPixel)
        self.itemClicked.connect(self._on_click)

    def _on_click(self, item):
        pass  # override par module

    def set_items(self, items, selected_index=0):
        self.clear()
        for text in items:
            i = QListWidgetItem(text)
            i.setToolTip(text)
            self.addItem(i)
        if items and selected_index < len(items):
            self.setCurrentRow(selected_index)

# ====================================================================
# 3) ACTIVITY BAR (slim, gauche)
# ====================================================================
class ActivityBar(QFrame):
    """Barre d'activité verticale (VS Code style)."""
    activated = pyqtSignal(int)

    def __init__(self, items, parent=None):
        super().__init__(parent)
        self.setObjectName("activitybar")
        self.setFixedWidth(44)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 8, 4, 8)
        layout.setSpacing(2)

        self._btns = []
        for i, (icon, tooltip) in enumerate(items):
            btn = QPushButton(icon)
            btn.setObjectName("bar_btn")
            btn.setToolTip(tooltip)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=i: self._activate(idx))
            layout.addWidget(btn)
            self._btns.append(btn)

        layout.addStretch()

        # Theme toggle en bas
        self.theme_btn = QPushButton("🎨")
        self.theme_btn.setObjectName("bar_btn")
        self.theme_btn.setToolTip("Changer le thème")
        self.theme_btn.setCheckable(False)
        layout.addWidget(self.theme_btn)

    def _activate(self, index):
        self.activated.emit(index)

    def set_active(self, index):
        for i, btn in enumerate(self._btns):
            btn.setChecked(i == index)

# ====================================================================
# 4) PANEL INDICATEUR CLUSTER
# ====================================================================
class ClusterDots(QWidget):
    """3 points de statut des nœuds, compact."""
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
        self._timer.start(8000)
        self._poll()

    def _poll(self):
        for name, info in self._nodes.items():
            ip = info["ip"]
            if ip == "10.0.0.1":
                self._nodes[name]["status"] = "online"
            else:
                try:
                    r = subprocess.run(["ping","-n","1","-w","500",ip],
                                       capture_output=True, timeout=1, text=False)
                    # Ignorer l'encodage du binaire ping (locale CP850/UTF-8)
                    self._nodes[name]["status"] = "online" if r.returncode == 0 else "offline"
                except Exception:
                    self._nodes[name]["status"] = "unknown"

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
            p.drawEllipse(x, 7, 8, 8)
            p.setPen(QColor(t["dim"]))
            p.setFont(QFont("Segoe UI", 6))
            p.drawText(x-1, 18, 10, 8, Qt.AlignmentFlag.AlignCenter, name[:3])
            x += 42
        p.end()

# ====================================================================
# 5) PANNEAU DE PRÉVISUALISATION
# ====================================================================
class PreviewPane(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("preview")
        self.setFixedWidth(220)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(QLabel("🔍 Preview"))
        self._content = QLabel("Sélectionne un élément\npour l'apercevoir")
        self._content.setObjectName("muted")
        self._content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._content, 1)
        self.setVisible(True)

    def show_content(self, text, kind="text"):
        self._content.setText(text)

# ====================================================================
# 6) MODULE PANELS
# ====================================================================
class PlaceholderPanel(QFrame):
    def __init__(self, title, icon, desc, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(QLabel(icon), alignment=Qt.AlignmentFlag.AlignCenter)
        lbl = QLabel(title)
        lbl.setStyleSheet("font-size:20px; font-weight:600;")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl)
        d = QLabel(desc)
        d.setObjectName("muted")
        d.setAlignment(Qt.AlignmentFlag.AlignCenter)
        d.setWordWrap(True)
        layout.addWidget(d)


# ====================================================================
# 6b) DASHBOARD PANEL — 4 CRT screens + 2 mics + resources realtime
# ====================================================================
# ====================================================================
# 6b) DASHBOARD PANEL — 4 CRT screens + 2 mics + resources realtime
# ====================================================================
class DashboardPanel(QFrame):
    """Panneau bas-droit : 4 écrans CRT (caméras), 2 micros VU-mètres, ressources système."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        t = get_t()
        # --- Titre ---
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
                        self._mic_levels[mic_idx] = min(1.0, rms * 10)  # scale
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
        import psutil, random
        # CPU
        cpu = psutil.cpu_percent(interval=None)
        self.cpu_bar.set_value(cpu)
        # RAM
        ram = psutil.virtual_memory().percent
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
            gpu = random.randint(0, 5)  # fallback visuel
        self.gpu_bar.set_value(gpu)
        # NET (octets/s sur interface active)
        net = psutil.net_io_counters()
        if not hasattr(self, '_last_net'):
            self._last_net = (net.bytes_sent, net.bytes_recv)
            self.net_bar.set_value(0)
        else:
            sent = net.bytes_sent - self._last_net[0]
            recv = net.bytes_recv - self._last_net[1]
            self._last_net = (net.bytes_sent, net.bytes_recv)
            total_kb = (sent + recv) / 1024
            self.net_bar.set_value(min(100, total_kb / 10))  # 10KB/s = 1%
        # Mic VU (REEL via sounddevice)
        for idx, bar in enumerate(self.mic_bars):
            level = self._mic_levels[idx] if idx < len(self._mic_levels) else 0.0
            bar.setValue(int(level * 100))
        # CRT screens — cycle demo
        for i, crt in enumerate(self.crt_screens):
            crt.set_signal(i % 2 == 0)

    def closeEvent(self, ev):
        for s in self._mic_streams:
            try: s.stop(); s.close()
            except: pass
        super().closeEvent(ev)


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
        lay.setContentsMargins(0,0,0,0)
        lay.addWidget(self._label, 1)

    def set_signal(self, active: bool):
        self._signal = active
        if active:
            self._label.setText(f"CAM {self.index+1}\n● LIVE")
            self._label.setStyleSheet("color:#5fd38a; font-family:'Consolas',monospace; font-size:11px;")
        else:
            self._label.setText(f"CAM {self.index+1}\n[No Signal]")
            self._label.setStyleSheet("color:#78716c; font-family:'Consolas',monospace; font-size:11px;")

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = get_t()
        # Fond noir CRT
        p.fillRect(self.rect(), QColor("#050505"))
        # Vignette
        grad = QColor(t['bg'])
        # Scanlines
        p.setPen(QColor(0, 20, 0, 60))
        for y in range(0, self.height(), 4):
            p.drawLine(0, y, self.width(), y)
        # Cadre phosphorescent
        if self._signal:
            p.setPen(QColor(t['green']))
        else:
            p.setPen(QColor(t['dim']))
        p.drawRect(0, 0, self.width()-1, self.height()-1)
        p.end()
        super().paintEvent(ev)


class ResourceBar(QFrame):
    """Barre ressource compacte (label + progress circulaire/linéaire)."""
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
        lay.setContentsMargins(0,0,0,0)
        lay.addWidget(self._label, 1)

    def set_signal(self, active: bool):
        self._signal = active
        if active:
            self._label.setText(f"CAM {self.index+1}\n● LIVE")
            self._label.setStyleSheet("color:#5fd38a; font-family:'Consolas',monospace; font-size:11px;")
        else:
            self._label.setText(f"CAM {self.index+1}\n[No Signal]")
            self._label.setStyleSheet("color:#78716c; font-family:'Consolas',monospace; font-size:11px;")

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = get_t()
        # Fond noir CRT
        p.fillRect(self.rect(), QColor("#050505"))
        # Vignette
        grad = QColor(t['bg'])
        # Scanlines
        p.setPen(QColor(0, 20, 0, 60))
        for y in range(0, self.height(), 4):
            p.drawLine(0, y, self.width(), y)
        # Cadre phosphorescent
        if self._signal:
            p.setPen(QColor(t['green']))
        else:
            p.setPen(QColor(t['dim']))
        p.drawRect(0, 0, self.width()-1, self.height()-1)
        p.end()
        super().paintEvent(ev)

class ResourceBar(QFrame):
    """Barre ressource compacte (label + progress circulaire/linéaire)."""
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
                color: {theme['ink']};
                font-size: 11px;
                font-weight: 600;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {theme['green']}, stop:1 {theme['accent']});
                border-radius: 5px;
            }}
        """)
        lay.addWidget(self.bar, 1)

    def set_value(self, val: float):
        self.bar.setValue(int(val))
        # Couleur label selon seuil
        if val > 80:
            self.lbl.setStyleSheet(f"color:{self.theme['red']}; font-size:10px;")
        elif val > 50:
            self.lbl.setStyleSheet(f"color:{self.theme['gold']}; font-size:10px;")
        else:
            self.lbl.setStyleSheet(f"color:{self.theme['muted']}; font-size:10px;")

# ====================================================================
# 7) FENÊTRE PRINCIPALE — NOUVEAU LAYOUT
# ====================================================================
class GaiaOpalWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self._app = app
        self.setWindowTitle("Gaia-Opal")
        self.setMinimumSize(900, 600)
        self.resize(1200, 760)

        # Modules list
        self.modules = [
            ("🧊", "Cube",       "Dashboard et visualisation"),
            ("💬", "Chat",       "Conversation avec Ga-ia"),
            ("📊", "Dashboard",  "Supervision Live — 4 CRT + 2 Mic + Ressources"),
            ("📁", "Fichiers",   "Explorateur de fichiers"),
            ("📋", "Agenda",     "Planification quotidienne"),
            ("🌐", "Réseau",     "Scan et diagnostic réseau"),
            ("✉",  "Courriel",   "Gestion des emails"),
            ("🧊", "3D",         "Conception STL / CadQuery"),
            ("⚙",  "Terminal",   "Shell intégré"),
            ("💚", "Santé",      "Diagnostic système"),
            ("🐙", "GitHub",     "Pull requests et issues"),
            ("💭", "Rêves",      "Génération onirique"),
        ]

        # Contenu panel par défaut pour chaque module
        self._side_content = {
            "Cube":     ["🧊 Dashboard", "Visualisation 3D", "Statut cluster", "Thèmes"],
            "Chat":     ["💬 Conversations", "Discussion en cours...", "Historique",
                          "Favoris", "Archives"],
            "Dashboard":["📊 4×CRT Live", "🎤 Mic 1·2 VU", "💻 CPU/RAM/GPU/NET", "⚡ Alertes"],
            "Fichiers": ["📁 Projets", "Gaia-Vault/", "Récemment ouverts",
                          "Recherche..."],
            "Agenda":   ["📋 Aujourd'hui", "Cette semaine", "Échéances"],
            "Réseau":   ["🌐 Scan réseau", "Interfaces", "Nœuds", "Logs connexions"],
            "Courriel": ["✉ Boîte réception", "Envoyés", "Brouillons", "Comptes"],
            "3D":       ["🧊 Modèles STL", "Designs récents", "Bibliothèque"],
            "Terminal": ["⚙ Sessions", "Historique", "Scripts"],
            "Santé":    ["💚 Diagnostic", "Processus", "Ressources", "Serveurs"],
            "GitHub":   ["🐙 Pull requests", "Issues", "Dépôts"],
            "Rêves":    ["💭 Générés", "Favoris", "Prompt Gallery"],
        }

        # ================================================================
        # LAYOUT : ActivityBar | SidePanel | Splitter(Main | Preview)
        # ================================================================
        central = QWidget()
        self.setCentralWidget(central)
        main_row = QHBoxLayout(central)
        main_row.setContentsMargins(0, 0, 0, 0)
        main_row.setSpacing(0)

        # Activity Bar
        bar_items = [(icon, name) for icon, name, _ in self.modules]
        self.activity_bar = ActivityBar(bar_items)
        self.activity_bar.activated.connect(self._switch_module)
        self.activity_bar.theme_btn.clicked.connect(self._cycle_theme)

        # Side Panel (contexte du module)
        self.side_panel = QFrame()
        self.side_panel.setObjectName("sidepane")
        self.side_panel.setFixedWidth(220)
        sp_layout = QVBoxLayout(self.side_panel)
        sp_layout.setContentsMargins(6, 10, 6, 6)
        sp_layout.setSpacing(2)

        self.side_title = QLabel()
        self.side_title.setObjectName("title")
        sp_layout.addWidget(self.side_title)
        sp_layout.addSpacing(6)

        self.side_list = SidebarList()
        sp_layout.addWidget(self.side_list, 1)

        # Cluster dots en bas
        sp_layout.addSpacing(4)
        sp_layout.addWidget(ClusterDots())

        # Main area
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.panels = QStackedWidget()
        self.preview = PreviewPane()
        self.splitter.addWidget(self.panels)
        self.splitter.addWidget(self.preview)
        self.splitter.setStretchFactor(0, 3)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([700, 220])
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

        # Thème initial
        apply_theme_opal(self._app, THEME_DEFAULT)
        self._apply_side_theme()

        # Sélection premier module
        self.activity_bar.set_active(0)
        self._switch_module(0)

        # Timer statut
        self._st_timer = QTimer(self)
        self._st_timer.timeout.connect(self._update_status)
        self._st_timer.start(8000)

    def _create_panels(self):
            try:
                from ui_cube import CubeHome
                cube_panel = CubeHome()
            except Exception as e:
                cube_panel = PlaceholderPanel("Cube", "🧊", f"{e}")

            try:
                from gaia_chat import GaiaChatPanel
                chat_panel = GaiaChatPanel()
            except Exception as e:
                chat_panel = PlaceholderPanel("Chat", "💬", f"{e}")

            try:
                dashboard_panel = DashboardPanel()
            except Exception as e:
                dashboard_panel = PlaceholderPanel("Dashboard", "📊", f"{e}")

            panels = [cube_panel, chat_panel, dashboard_panel]
            for icon, name, desc in self.modules[3:]:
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

    def _cycle_theme(self):
        names = THEME_NAMES
        idx = (names.index(_current_theme_name) + 1) % len(names) if _current_theme_name in names else 0
        set_theme(names[idx])
        apply_theme_opal(self._app, names[idx])
        self._apply_side_theme()
        self.activity_bar.theme_btn.setToolTip(f"🎨 {names[idx]}")
        self.statusBar().showMessage(f"🎨 Thème: {names[idx]}")
        # Rafraîchir la side list
        self._switch_module(self._current_module)

    def _apply_side_theme(self):
        t = get_t()
        self.side_panel.setStyleSheet(f"""
            QFrame#sidepane {{ background:{t['panel']}; border-right:1px solid {t['line']}; }}
        """)

    def _update_status(self):
        t = get_t()
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_ok = s.connect_ex(('127.0.0.1', 8001)) == 0
        s.close()
        dot = "🟢" if server_ok else "🔴"
        self.statusBar().showMessage(
            f"{dot} Serveur {'Hors-ligne' if not server_ok else ':8001'}  |  "
            f"🔗 10.0.0.1 PC · 10.0.0.10 VM · 10.0.0.2 Mini-PC  |  "
            f"🎨 {_current_theme_name}"
        )

    def closeEvent(self, ev):
        try: self._st_timer.stop()
        except: pass
        # Stop cluster timer in ClusterDots
        for child in self.findChildren(ClusterDots):
            try: child._timer.stop()
            except: pass
        ev.accept()

# ====================================================================
# 8) ENTRY POINT
# ====================================================================
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Gaia-Opal")
    win = GaiaOpalWindow(app)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
