"""ui/widgets/crt.py — CRTWidget (écran cathodique) + CRTStack (4 caméras permanents).

Style tube : scanlines horizontales, vignette, glow vert phosphor, coins
arrondis, léger flicker. Utilisé comme overlay permanent en bas-droite.
"""
from PyQt6.QtWidgets import QFrame, QGridLayout, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen, QRadialGradient, QBrush, QFont

from ui.themes import get_t


class CRTWidget(QFrame):
    """Écran style CRT (scanlines, vignette, glow phosphor)."""
    def __init__(self, index, parent=None):
        super().__init__(parent)
        self.index = index
        self.setMinimumSize(160, 110)
        self.setFrameShape(QFrame.Shape.Box)
        self._signal = False
        self._flicker = 0.85
        self._label = QLabel(f"CAM {index+1}\n[NO SIGNAL]", self)
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setStyleSheet(
            "color:#5fd38a; font-family:'Consolas',monospace; font-size:10px;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.addWidget(self._label, 1)
        # léger flicker phosphor
        self._ft = QTimer(self)
        self._ft.timeout.connect(self._tick_flicker)
        self._ft.start(120)

    def _tick_flicker(self):
        import random
        self._flicker = 0.7 + random.random() * 0.3
        self.update()

    def set_signal(self, active: bool):
        self._signal = active
        txt = f"CAM {self.index+1}\n● LIVE" if active else f"CAM {self.index+1}\n[NO SIGNAL]"
        self._label.setText(txt)

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        # fond phosphor sombre
        p.fillRect(rect, QColor("#031a0c") if self._signal else QColor("#0a0a0a"))
        # vignette radiale
        grad = QRadialGradient(rect.center(), rect.width() * 0.7)
        c = QColor("#5fd38a") if self._signal else QColor("#222")
        grad.setColorAt(0, c)
        grad.setColorAt(1, QColor("transparent"))
        p.setBrush(QBrush(grad))
        p.setOpacity(0.10 * self._flicker)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(rect)
        p.setOpacity(1.0)
        # scanlines
        p.setPen(QPen(QColor(0, 0, 0, 70), 1))
        y = 0
        while y < rect.height():
            p.drawLine(0, y, rect.width(), y)
            y += 3
        # bord tube
        p.setPen(QPen(QColor("#2a2a2a"), 2))
        p.drawRect(rect.adjusted(1, 1, -1, -1))
        p.end()
        super().paintEvent(ev)


class CRTStack(QFrame):
    """Alias historique -> MonitorStack (ressources en haut, CRT+MIC en bas)."""
    pass


class MonitorStack(QFrame):
    """Overlay permanent bas-droite : ressources (haut) + 4 CRT + 2 MIC (bas)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("monitorstack")
        self.setStyleSheet("QFrame#monitorstack { background:rgba(10,10,10,0.90); "
                           "border:1px solid #2a2a2a; border-radius:10px; }")
        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.setContentsMargins(8, 8, 8, 8)

        # --- HAUT : ressources système ---
        from ui.themes import get_t
        t = get_t()
        res_title = QLabel("RESSOURCES")
        res_title.setStyleSheet("color:#5fd38a; font-family:'Consolas',monospace; font-size:9px; font-weight:bold;")
        layout.addWidget(res_title)
        res_row = QHBoxLayout()
        res_row.setSpacing(6)
        self.res_bars = {}
        for nm in ("CPU", "RAM", "GPU", "NET"):
            vbox = QVBoxLayout()
            lbl = QLabel(nm)
            lbl.setStyleSheet("color:#a8a29e; font-size:8px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vbox.addWidget(lbl)
            bar = QProgressBar()
            bar.setRange(0, 100); bar.setValue(0); bar.setTextVisible(True)
            bar.setFormat("%p%"); bar.setFixedHeight(10)
            bar.setStyleSheet(f"""
                QProgressBar {{ border:1px solid {t['line']}; border-radius:3px; background:#031a0c; }}
                QProgressBar::chunk {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #5fd38a, stop:1 {t['accent']}); border-radius:2px; }}
            """)
            self.res_bars[nm] = bar
            vbox.addWidget(bar)
            res_row.addLayout(vbox)
        layout.addLayout(res_row)

        # --- BAS : 4 CRT (2x2) ---
        grid = QGridLayout()
        grid.setSpacing(4)
        self.crt_screens = []
        for i in range(4):
            crt = CRTWidget(index=i)
            self.crt_screens.append(crt)
            r, c = divmod(i, 2)
            grid.addWidget(crt, r, c)
        layout.addLayout(grid, 1)

        # --- MIC (sous les CRT) ---
        mic_row = QHBoxLayout()
        mic_row.setSpacing(8)
        self.mic_bars = []
        for m in range(2):
            vbox = QVBoxLayout()
            lbl = QLabel(f"MIC {m+1}")
            lbl.setStyleSheet("color:#5fd38a; font-family:'Consolas',monospace; font-size:9px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vbox.addWidget(lbl)
            bar = QProgressBar()
            bar.setRange(0, 100); bar.setValue(0); bar.setTextVisible(False)
            bar.setFixedHeight(54); bar.setOrientation(Qt.Orientation.Vertical)
            bar.setStyleSheet(f"""
                QProgressBar {{ border:1px solid {t['line']}; border-radius:4px; background:#031a0c; }}
                QProgressBar::chunk {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #5fd38a, stop:1 {t['accent']}); border-radius:3px; }}
            """)
            self.mic_bars.append(bar)
            vbox.addWidget(bar, 1, alignment=Qt.AlignmentFlag.AlignCenter)
            mic_row.addLayout(vbox)
        layout.addLayout(mic_row)

    def set_signals(self, states):
        for crt, s in zip(self.crt_screens, states):
            crt.set_signal(s)

    def set_mic_levels(self, levels):
        for bar, lvl in zip(self.mic_bars, levels):
            bar.setValue(int(lvl))

    def set_res_levels(self, levels):
        for nm, lvl in levels.items():
            if nm in self.res_bars:
                self.res_bars[nm].setValue(int(lvl))


