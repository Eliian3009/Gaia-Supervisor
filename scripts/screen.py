import os
os.environ['QT_QPA_PLATFORM'] = 'windows'
import sys
import bootstrap
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtCore import QTimer
import time

app = QApplication(sys.argv)

# Créer une fenêtre de test
window = QWidget()
window.setWindowTitle('Gaia-Opal v9.3')
window.setGeometry(100, 100, 1200, 800)
layout = QVBoxLayout(window)
lbl = QLabel('Chargement...')
layout.addWidget(lbl)

# Charger Gaia-Opal
from gaia_opal_v93 import GaiaOpalWindow

gaia = GaiaOpalWindow()
gaia.show()

time.sleep(2)

pages = ['Accueil', 'Chat', 'Réseau', 'Création', 'Vision', 'Configuration']
for page in pages:
    gaia._on_nav(page)
    app.processEvents()
    time.sleep(1.5)
    screen = QGuiApplication.primaryScreen()
    pixmap = screen.grabWindow(gaia.winId())
    pixmap.save(f'C:/Users/sangoku/Gaia-Supervisor/docs/roadmap/final_{page.lower()}.png')
    print(f'OK: {page}')

print('Terminé')
sys.exit(0)
