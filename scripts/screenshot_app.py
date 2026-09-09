"""Capture des screenshots de Gaia-Opal."""
import os
import sys
import bootstrap
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QGuiApplication
from gaia_opal_v93 import GaiaOpalWindow
import time

def main():
    os.environ['QT_QPA_PLATFORM'] = 'windows'
    app = QApplication(sys.argv)
    window = GaiaOpalWindow()
    window.show()
    
    # Attendre que la fenêtre soit prête
    app.processEvents()
    time.sleep(2)
    
    pages = ['Accueil', 'Chat', 'Réseau', 'Création', 'Vision', 'Configuration']
    for page in pages:
        window._on_nav(page)
        app.processEvents()
        time.sleep(1.5)
        screen = QGuiApplication.primaryScreen()
        pixmap = screen.grabWindow(window.winId())
        pixmap.save(f'C:/Users/sangoku/Gaia-Supervisor/docs/roadmap/final_{page.lower()}.png')
        print(f'Screenshot {page} OK')
    
    time.sleep(1)
    print('Terminé')
    sys.exit(0)

if __name__ == '__main__':
    main()
