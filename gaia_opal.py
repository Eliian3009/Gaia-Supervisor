#!/usr/bin/env python3
"""Gaia-Opal — Entry point (shell mince).

Toute l'UI vit dans ui/ (ui.main_window.GaiaOpalWindow). Ce fichier ne fait
qu'instancier l'application. Norme : aucune logique UI ici, aucun import circulaire.
"""
import sys
import subprocess
import socket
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


def _server_up(host, port, timeout=0.4):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        s.close()


def ensure_server():
    """Lance le serveur local (supervisor.py) si :8001 ne repond pas.

    Le serveur utilise le venv D:\\Gaia\\.venv (cv2/face_engine/voice_engine).
    L'EXE bundle n'a pas ces modules -> le backend doit tourner en process separe.
    """
    host = gc.cfg("server_host", "127.0.0.1")
    port = gc.cfg("server_port", 8001)
    if _server_up(host, port):
        return  # deja up (start_gaia.bat ou manuel)
    # Chercher le venv Gaia
    venv_py = HERE / ".." / ".." / ".."  # fallback
    candidates = [
        Path(r"D:\Gaia\.venv\Scripts\python.exe"),
        HERE / ".venv" / "Scripts" / "python.exe",
        Path(sys.executable),
    ]
    py = next((c for c in candidates if c.exists()), None)
    if not py:
        print("[ensure_server] aucun python de serveur trouve -> peripheriques morts")
        return
    # supervisor.py vit dans le REPO SOURCE (configurable via gaia.json 'repo_path').
    # En EXE bundle, HERE = _internal/ -> le .py n'y est pas (bundlé dans le PYZ).
    # En dev, HERE = repo root.
    repo_path = gc.cfg("repo_path", "")
    srv = None
    for base in (Path(repo_path) if repo_path else Path(), HERE.parent, HERE, Path.cwd()):
        cand = base / "supervisor.py"
        if cand.exists():
            srv = cand
            break
    if srv is None:
        print("[ensure_server] supervisor.py introuvable "
              "(repo_path vide ou chemin invalide dans gaia.json)")
        return
    try:
        # detached -> survive a la fermeture de l'EXE
        subprocess.Popen(
            [str(py), str(srv)],
            cwd=str(srv.parent),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )
        print(f"[ensure_server] serveur lance via {py.name}")
    except Exception as e:
        print(f"[ensure_server] echec lancement: {e}")

def main():
    ensure_server()
    app = QApplication(sys.argv)
    apply_theme_opal(app, THEME_DEFAULT)
    win = mw.GaiaOpalWindow(app)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
