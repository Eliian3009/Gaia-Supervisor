"""Captures reelles de l'UI Ga-ia-OS (offscreen). Force DejaVuSans + QSS sombre
pour un rendu lisible (texte clair sur fond sombre). Temp, deleted after run."""
import os, sys, traceback
from pathlib import Path
REPO = Path(r"C:\Users\sangoku\Gaia-Supervisor")
SHOTS = REPO / "ui_redesign_5types" / "shots"
SHOTS.mkdir(parents=True, exist_ok=True)
FONT = r"C:\Users\sangoku\AppData\Local\hermes\hermes-agent\venv\Lib\site-packages\fpdf\fonts\DejaVuSans.ttf"
sys.path.insert(0, str(REPO))
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QSizePolicy, QProgressBar)
from PyQt6.QtGui import QFont, QFontDatabase, QColor
from PyQt6.QtCore import Qt

app = QApplication(sys.argv)
# Force une police lisible (Arial Windows = latin complet FR) pour TOUTE l'UI
import glob
_CANDIDATES = [
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:/Users/sangoku/AppData/Local/hermes/hermes-agent/venv/Lib/site-packages/fpdf/fonts/DejaVuSans.ttf",
    FONT,
]
FONT_PATH = next((c for c in _CANDIDATES if Path(c).exists()), None)
FAM = "DejaVu Sans"
if FONT_PATH:
    fid = QFontDatabase.addApplicationFont(FONT_PATH)
    fams = QFontDatabase.applicationFontFamilies(fid) if fid >= 0 else []
    FAM = fams[0] if fams else FAM
_app_font = QFont(FAM, 10)
app.setFont(_app_font)
print("Font:", FAM, "from", FONT_PATH)

# QSS sombre global (theme Orange Rouille) — lit tout en ambre/glass
QSS = f"""
QWidget {{ background-color:#1a120a; color:#f0ebe1; font-family:'{FAM}'; }}
QFrame {{ background-color:#1a120a; }}
QLabel {{ color:#f0ebe1; background:transparent; }}
QLineEdit {{ background:#262019; color:#f0ebe1; border:1px solid #38322b; border-radius:8px; padding:6px 8px; font-family:'{FAM}'; }}
QPushButton {{ background:#262019; color:#f0ebe1; border:1px solid #38322b; border-radius:8px; padding:6px 10px; font-family:'{FAM}'; }}
QPushButton:hover {{ border-color:#e8870c; }}
QProgressBar {{ background:#171412; border:1px solid #38322b; border-radius:6px; max-height:10px; }}
QProgressBar::chunk {{ background:#e8870c; border-radius:5px; }}
"""
app.setStyleSheet(QSS)

def render(widget, name, w=620, h=420):
    widget.setStyleSheet(QSS) if hasattr(widget,"setStyleSheet") else None
    widget.adjustSize(); widget.repaint()
    sz = widget.sizeHint()
    W = max(w, sz.width()+20); H = max(h, sz.height()+20)
    widget.resize(W,H); widget.repaint()
    pix = widget.grab()
    out = SHOTS/name
    pix.save(str(out))
    print(f"  {name}: {pix.width()}x{pix.height()} {'OK' if pix.width()>50 and pix.height()>50 else 'EMPTY'}")

def safe(name, fn):
    try:
        fn(); print("OK", name)
    except Exception as e:
        print("FAIL", name, repr(e)); traceback.print_exc()

# ---- En-tete 4 modes (reconstruit) ----
def shot_header():
    root = QFrame(); root.setObjectName("gaia_minimal_root")
    root.setStyleSheet("QFrame#gaia_minimal_root{background:#1a120a;}")
    root.setFixedSize(640, 90)
    lay = QHBoxLayout(root); lay.setContentsMargins(10,10,10,10); lay.setSpacing(8)
    brand = QLabel("Ga-ia"); brand.setStyleSheet("color:#e8870c;font-weight:600;font-size:16px;")
    lay.addWidget(brand)
    for m in ["Chat","Monitor","Operate","Compose"]:
        b = QPushButton(m); b.setFixedSize(110,40)
        if m=="Chat": b.setStyleSheet("QPushButton{background:#e8870c;color:#0c0a09;border:1px solid #e8870c;border-radius:10px;}")
        lay.addWidget(b)
    lay.addStretch(1)
    render(root, "shot_header.png", 640, 90)
safe("header", shot_header)

# ---- MonitoringDashboard ----
def shot_monitor():
    from ui.monitoring_dashboard import MonitoringDashboard
    w = MonitoringDashboard()
    render(w, "shot_mode_monitor.png", 640, 430)
safe("monitor", shot_monitor)

# ---- Chat (CenterStage) ----
def shot_chat():
    from ui.center_stage import CenterStage
    w = CenterStage()
    render(w, "shot_mode_chat.png", 640, 430)
safe("chat", shot_chat)

# ---- Operate (SurfaceViews grille) ----
def shot_operate():
    try:
        from ui.surface_views import OperateView
        w = OperateView()
    except Exception:
        from ui.surface_views import SurfaceViews
        w = SurfaceViews(); w.switch("operate")
    render(w, "shot_mode_operate.png", 640, 430)
safe("operate", shot_operate)

# ---- Compose (SurfaceViews compose) ----
def shot_compose():
    try:
        from ui.surface_views import ComposeView
        w = ComposeView()
    except Exception:
        from ui.surface_views import SurfaceViews
        w = SurfaceViews(); w.switch("compose")
    render(w, "shot_mode_compose.png", 640, 430)
safe("compose", shot_compose)

# ---- ComposeCanvas ----
def shot_canvas():
    from ui.compose_canvas import ComposeCanvas
    w = ComposeCanvas()
    render(w, "shot_composecanvas.png", 640, 430)
safe("canvas", shot_canvas)

# ---- CommandPalette ----
def shot_palette():
    from ui.command_palette import CommandPalette
    w = CommandPalette()
    w._populate("chat")
    render(w, "shot_commandpalette.png", 520, 360)
safe("palette", shot_palette)

# ---- Panneaux apps ----
def shot_panel(app_id, name):
    try:
        import apps.registry as R
        spec = next((s for s in R.list_apps() if s.app_id == app_id), None)
        if spec is None:
            print("  panel MISSING", app_id); return False
        mod = __import__(spec.factory_path, fromlist=[spec.class_name])
        w = getattr(mod, spec.class_name)()
        render(w, name, 560, 430)
        return True
    except Exception as e:
        print("  panel FAIL", app_id, repr(e)); return False

safe("settings_panel", lambda: shot_panel("settings","shot_panel_settings.png"))
safe("mail_panel", lambda: shot_panel("mail","shot_panel_mail.png"))
safe("knowledge_panel", lambda: shot_panel("knowledge","shot_panel_knowledge.png"))

print("DONE captures")
