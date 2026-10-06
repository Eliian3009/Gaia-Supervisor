#!/usr/bin/env python3
"""Captures screenshots de toutes les pages Gaia-Opal pour le README."""
import os, sys

os.environ['QT_QPA_PLATFORM'] = 'windows'

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import QTimer
from pathlib import Path

sys.path.insert(0, str(Path('.').resolve()))
import gaia_opal

OUT = Path('docs/validation/screenshots')
OUT.mkdir(parents=True, exist_ok=True)

SCREENSHOTS = {
    'Accueil': 'cube.png',
    'Chat': 'chat.png',
    'Projet': 'projet.png',
    'Réseau': 'reseau.png',
    'Création': 'creation_hub.png',
    'Appareil': 'appareil.png',
    'Gestion connaissance': 'connaissance.png',
    'Configuration': 'settings.png',
    'Danger': 'danger.png',
    'Vision': 'vision.png',
    'DeepTutor': 'deeptutor.png',
    'Reconnaissance': 'FaceRecognition.png',
    'Voix': 'voice.png',
    'Providers': 'providers.png',
    'Documents': 'rag.png',
}

app = QApplication([])
window = gaia_opal.GaiaOpalWindow()
window.show()
window.resize(1200, 800)

def capture_page(label: str):
    """Capture la fenêtre entière après navigation vers la page."""
    page = window.page_by_label.get(label)
    if page is None:
        print(f'  ⚠ Page introuvable: {label}')
        return False
    
    idx = window.center_stack.indexOf(page)
    if idx < 0:
        print(f'  ⚠ Page non dans le stack: {label}')
        return False
    
    window.center_stack.setCurrentIndex(idx)
    app.processEvents()
    QTimer.singleShot(200, lambda: app.processEvents())
    app.processEvents()
    
    # Capture fenêtre entière avec polices Windows DirectWrite natives
    pixmap = window.grab()
    
    if pixmap.isNull() or pixmap.size().isEmpty():
        print(f'  ⚠ Capture nulle pour {label}')
        return False
    
    fname = SCREENSHOTS.get(label, f'{label.lower().replace(" ", "_")}.png')
    path = OUT / fname
    pixmap.save(str(path))
    print(f'  ✅ {label:25s} → {fname} ({pixmap.size().width()}×{pixmap.size().height()})')
    return True

print('📸 Capture des pages Gaia-Opal')
print('=' * 60)

for label in SCREENSHOTS:
    capture_page(label)

window.close()
print()
pngs = list(OUT.glob('*.png'))
print(f'📁 {len(pngs)} screenshots dans {OUT.absolute()}')
