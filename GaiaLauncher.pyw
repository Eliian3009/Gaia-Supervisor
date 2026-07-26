"""GaiaLauncher.pyw - Lanceur PROPRE pour Gaia-Supervisor (Windows).

- Icone dans la barre des taches (system tray), AUCUNE fenetre noire.
- Instance UNIQUE (mutex Windows) : jamais de conflit de port 8001.
- Demarre supervisor.py en cache ; le RELANCE automatiquement s'il crash.
- Si un serveur tourne deja sur 8001 (autre process), on se contente
  d'ouvrir l'UI et d'agir comme client.
- Menu tray : Ouvrir l'interface / Redemarrer / Quitter.

100% local. Aucune donnee externe.
"""
import os
import sys
import time
import socket
import subprocess
import threading

import win32event
import win32api
import win32con
import winerror
import pystray
from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
VENV_PY = r"D:\Gaia\.venv\Scripts\pythonw.exe"
SUP = os.path.join(BASE, "supervisor.py")
PORT = 8001
URL = f"http://127.0.0.1:{PORT}/"

MUTEX_NAME = "Global\\GaiaSupervisorLauncher"


# ---------------------------------------------------------------------------
# icone (cercle orange sur fond sombre, style Gaia)
# ---------------------------------------------------------------------------
def _make_icon():
    img = Image.new("RGBA", (64, 64), (20, 20, 24, 255))
    d = ImageDraw.Draw(img)
    d.ellipse((14, 14, 50, 50), fill=(255, 140, 30, 255))
    d.ellipse((26, 26, 38, 38), fill=(20, 20, 24, 255))
    return img


# ---------------------------------------------------------------------------
# port libre ?
# ---------------------------------------------------------------------------
def _port_free(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


# ---------------------------------------------------------------------------
# gestion du process superviseur
# ---------------------------------------------------------------------------
_proc = None
_proc_lock = threading.Lock()


def _start_server():
    """Lance supervisor.py en cache (pythonw = pas de console)."""
    global _proc
    with _proc_lock:
        if _proc is not None and _proc.poll() is None:
            return
        _proc = subprocess.Popen(
            [VENV_PY, SUP],
            cwd=BASE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000,  # CREATE_NO_WINDOW
        )


def _watchdog():
    """Surveille le serveur et le relance s'il meurt (sauf si on quitte)."""
    while not _quit.is_set():
        time.sleep(3)
        if _quit.is_set():
            break
        if _port_free(PORT):
            # plus rien sur le port -> on redemarre (sauf si un autre
            # process superviseur tourne deja, alors on laisse faire)
            if not _external_server():
                _start_server()
    # a la sortie : on tue notre serveur
    with _proc_lock:
        if _proc is not None and _proc.poll() is None:
            _proc.terminate()


def _external_server():
    """True si un AUTRE process ecoute deja sur 8001 (on ne le tue pas)."""
    if _port_free(PORT):
        return False
    # le port est pris. Est-ce nous (_proc) ?
    with _proc_lock:
        if _proc is not None and _proc.poll() is None:
            return False  # c'est nous
    return True


# ---------------------------------------------------------------------------
# actions menu
# ---------------------------------------------------------------------------
def _open_ui(icon=None, item=None):
    os.startfile(URL)


def _restart(icon=None, item=None):
    global _proc
    with _proc_lock:
        if _proc is not None and _proc.poll() is None:
            _proc.terminate()
    time.sleep(1)
    _start_server()
    time.sleep(3)
    _open_ui()


def _quit_app(icon=None, item=None):
    _quit.set()
    icon.stop()


_quit = threading.Event()


def main():
    # instance unique
    mutex = win32event.CreateMutex(None, False, MUTEX_NAME)
    if win32api.GetLastError() == winerror.ERROR_ALREADY_EXISTS:
        # un lanceur tourne deja -> on ouvre juste l'UI et on sort
        try:
            os.startfile(URL)
        except Exception:
            pass
        sys.exit(0)

    # demarrage serveur si besoin
    if _port_free(PORT):
        _start_server()
    time.sleep(2)
    _open_ui()

    # watchdog en arriere-plan
    threading.Thread(target=_watchdog, daemon=True).start()

    icon = pystray.Icon(
        "GaiaSupervisor",
        _make_icon(),
        "Gaia-Supervisor",
        menu=pystray.Menu(
            pystray.MenuItem("Ouvrir l'interface", _open_ui),
            pystray.MenuItem("Redemarrer", _restart),
            pystray.MenuItem("Quitter", _quit_app),
        ),
    )
    icon.run()


if __name__ == "__main__":
    main()
