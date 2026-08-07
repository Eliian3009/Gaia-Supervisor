#!/usr/bin/env python3
"""Capture PNG reelle du panneau Live Creations -> dossier PERMANENT (pas TEMP).
Preuve visuelle du comportement live (feed + filtres + cartes), livrable sans purge."""
import os, sys, time, tempfile
from pathlib import Path

REPO = Path(r"C:\Users\sangoku\Documents\Gaia-Opal-Work")
CAPDIR = REPO / "captures"
CAPDIR.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(REPO), str(REPO/"core"), str(REPO/"modules"), str(REPO/"kernel"), str(REPO/"tests")]
os.environ.update(GAIA_BASE=str(REPO), GAIA_AUTOPILOT="1", QT_QPA_PLATFORM="offscreen")

import bootstrap
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QImage, QColor
from core.creations_bus import emit_creation
import gaia_opal
from gaia_opal import GaiaOpalWindow

# images factices pour peupler le feed
gd = REPO/"memory"/"generations"; gd.mkdir(parents=True, exist_ok=True)
md = REPO/"memory"/"models"; md.mkdir(parents=True, exist_ok=True)
def fake_png(name, hexa):
    im = QImage(256,256,QImage.Format.Format_RGB32); im.fill(QColor(hexa))
    p = gd/name; im.save(str(p)); return p
p1 = fake_png("__cap_a.png", "#14b8a6")
p2 = fake_png("__cap_b.png", "#f59e0b")
s  = md/"__cap_piece.stl"; s.write_text("solid sample end solid")

app = QApplication([])
w = GaiaOpalWindow(app); w.show()
lc = w.live_creations
emit_creation(str(p1), "image"); emit_creation(str(p2), "image"); emit_creation(str(s), "3d")
app.processEvents(); time.sleep(0.3); app.processEvents()

out = CAPDIR / "live_creations_capture.png"
lc.show(); lc.adjustSize(); lc.repaint()
ok = lc.grab().toImage().save(str(out))
print(f"CAPTURE_OK={ok} path={out} size={lc.grab().width()}x{lc.grab().height()} feed={lc.feed.count()}")

for f in (p1, p2, s):
    try: f.unlink()
    except Exception: pass
print("DONE")
