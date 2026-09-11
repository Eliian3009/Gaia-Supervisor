"""Script pour générer les captures d'écran de toutes les apps Gaia-Opal.

Charge une police TTF pour éviter les rectangles en mode headless.
"""
import sys
import os
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QSize
from PyQt6.QtGui import QFont, QFontDatabase

app = QApplication.instance() or QApplication(sys.argv)

# Charger une police TTF pour éviter les rectangles
font_path = ROOT / "scripts" / "segoeui.ttf"
if font_path.exists():
    font_id = QFontDatabase.addApplicationFont(str(font_path))
    if font_id != -1:
        families = QFontDatabase.applicationFontFamilies(font_id)
        if families:
            app.setFont(QFont(families[0], 10))
            print(f"✅ Police chargée: {families[0]}")
    else:
        print("⚠️ Impossible de charger la police TTF, utilisation Segoe UI")
        app.setFont(QFont("Segoe UI", 10))
else:
    app.setFont(QFont("Segoe UI", 10))

# Logger
log_lines = []
def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    log_lines.append(line)
    print(line)

def capture_widget(widget, filename):
    """Capture un widget et sauvegarde en PNG."""
    filepath = ROOT / "docs" / "validation" / "screenshots" / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    widget.show()
    widget.setMinimumSize(QSize(1200, 800))
    widget.resize(QSize(1200, 800))
    app.processEvents()
    
    pixmap = widget.grab()
    pixmap.save(str(filepath), "PNG")
    log(f"OK {filename} ({pixmap.width()}x{pixmap.height()})")
    widget.hide()

# Liste des apps
from apps.registry import _APPS

log(f"Début capture {len(_APPS)} apps...")
success = 0
failed = 0
errors = []

for spec in _APPS:
    app_id = spec.app_id
    try:
        mod = __import__(spec.factory_path, fromlist=[spec.class_name])
        cls = getattr(mod, spec.class_name)
        panel = cls()
        capture_widget(panel, f"{app_id}.png")
        success += 1
    except Exception as e:
        log(f"ERREUR {app_id}: {e}")
        failed += 1
        errors.append(f"{app_id}: {e}")

log(f"Terminé: {success} succès, {failed} échecs")

# Sauvegarder le log
log_file = ROOT / "logs" / f"capture_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
log_file.parent.mkdir(exist_ok=True)
with open(log_file, "w", encoding="utf-8") as f:
    f.write("\n".join(log_lines))

print(f"\n📊 Rapport: total={len(_APPS)}, success={success}, failed={failed}")
if errors:
    print("❌ Erreurs:")
    for e in errors:
        print(f"  - {e}")
