"""Script pour générer les captures d'écran Pentest Hub et RAG."""
import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

os.environ["GAIA_TEST_MODE"] = "1"

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QSize
from PyQt6.QtGui import QFont, QFontDatabase

app = QApplication.instance() or QApplication(sys.argv)

# Configurer la police pour éviter les rectangles
font = QFont("Segoe UI", 10)
font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
app.setFont(font)

# Charger une police système si disponible
font_db = QFontDatabase()
available = font_db.families()
if "Inter" in available:
    app.setFont(QFont("Inter", 10))
elif "Arial" in available:
    app.setFont(QFont("Arial", 10))

def capture_widget(widget, filename):
    """Capture un widget et sauvegarde en PNG."""
    widget.show()
    widget.setMinimumSize(QSize(1200, 800))
    widget.resize(QSize(1200, 800))
    app.processEvents()
    
    pixmap = widget.grab()
    filepath = ROOT / "docs" / "validation" / "screenshots" / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    pixmap.save(str(filepath), "PNG")
    print(f"✅ {filename} sauvegardé ({pixmap.width()}x{pixmap.height()})")
    widget.hide()

# Capturer Pentest Hub
try:
    from apps.pentest_hub.panel import PentestHubPanel
    panel = PentestHubPanel()
    capture_widget(panel, "pentest_hub.png")
except Exception as e:
    print(f"❌ Pentest Hub: {e}")

# Capturer RAG
try:
    from apps.rag.panel import RagPanel
    panel = RagPanel()
    capture_widget(panel, "rag.png")
except Exception as e:
    print(f"❌ RAG: {e}")

print("\n🎉 Génération terminée !")
