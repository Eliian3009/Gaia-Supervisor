#!/usr/bin/env python3
"""Gaia-Opal — Entry point (shell mince).

Toute l'UI vit dans ui/ (ui.main_window.GaiaOpalWindow). Ce fichier ne fait
qu'instancier l'application. Norme : aucune logique UI ici, aucun import circulaire.

Le serveur local (supervisor.py :8001) est gere par core.server_life :
- ensure_server() au demarrage
- stop_server() a la fermeture (via main_window.closeEvent)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for d in (".", "core", "modules", "kernel"):
    sys.path.insert(0, str(HERE / d))

from PyQt6.QtWidgets import QApplication

# Registre d'erreurs runtime (capture excepthook global/thread + messages Qt)
# -> D:\Gaia\logs\gaia_opal_errors.log (utile pour debugger l'EXE en usage reel)
try:
    from core.error_log import install as install_error_log
    install_error_log()
except Exception:
    pass

import ui.main_window as mw
from ui.themes import apply_theme_opal, THEME_DEFAULT

import gaia_common as gc
from core.server_life import ensure_server, stop_server


def main():
    ensure_server()
    app = QApplication(sys.argv)
    apply_theme_opal(app, THEME_DEFAULT)
    win = mw.GaiaOpalWindow(app)
    win.show()
    code = app.exec()
    # Fermeture : ne JAMAIS laisser le serveur / un log ouvert.
    stop_server()
    sys.exit(code)


if __name__ == "__main__":
    main()