"""Screen capture for Ga-iA-Opal-V0.1"""
import os
os.environ['QT_QPA_PLATFORM'] = 'windows'
import sys
import time

import bootstrap
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QGuiApplication

from gaia_opal import GaiaOpalWindow

def main():
    app = QApplication(sys.argv)
    window = GaiaOpalWindow()
    window.show()
    
    # Wait for window to be ready
    app.processEvents()
    time.sleep(2)
    
    pages = ['Accueil', 'Chat', 'Réseau', 'Création', 'Vision', 'Configuration']
    for page in pages:
        window._on_nav(page)
        app.processEvents()
        time.sleep(1.5)
        screen = QGuiApplication.primaryScreen()
        pixmap = screen.grabWindow(window.winId())
        filename = f'C:/Users/sangoku/Gaia-Supervisor/docs/roadmap/final_{page.lower()}.png'
        pixmap.save(filename)
        print(f'Screenshot saved: {filename}')
    
    time.sleep(1)
    print('Done!')

if __name__ == '__main__':
    main()
