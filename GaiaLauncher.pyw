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
import json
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


def _venv_python() -> str:
    """Python du venv Gaia (GAIA_BASE > dossier du lanceur) — pas de chemin machine en dur."""
    env_base = os.environ.get("GAIA_BASE", BASE)
    if sys.platform == "win32":
        names = (
            os.path.join(".venv", "Scripts", "pythonw.exe"),
            os.path.join(".venv", "Scripts", "python.exe"),
        )
    else:
        names = (os.path.join(".venv", "bin", "python"),)
    for root in (env_base, BASE):
        for rel in names:
            cand = os.path.join(root, rel)
            if os.path.isfile(cand):
                return cand
    return sys.executable


VENV_PY = _venv_python()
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
# ouverture UI : NOUVELLE FENETRE + dedoublonnage (une seule fenetre Gaia)
# ---------------------------------------------------------------------------
import win32gui
import win32process
import subprocess as _sp

_UI_STATE = os.path.join(BASE, "ui_window.json")


def _detect_browser_exe():
    """Retourne le chemin de l'exe du navigateur par defaut (ou None)."""
    import winreg
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\Shell\Associations\UrlAssociations\http\UserChoice")
        progid = winreg.QueryValueEx(key, "ProgId")[0]
        winreg.CloseKey(key)
        key2 = winreg.OpenKey(winreg.HKEY_CLASSES_ROOT,
            f"{progid}\\shell\\open\\command")
        cmd = winreg.QueryValueEx(key2, "")[0]
        winreg.CloseKey(key2)
        # extrait le 1er token entre quotes (chemin exe)
        import re as _re
        m = _re.search(r'"([^"]+\.exe)"', cmd)
        if m:
            return m.group(1)
    except Exception:
        pass
    # fallback : cherche les navigateurs connus
    for name in ("chrome.exe", "msedge.exe", "brave.exe", "firefox.exe"):
        for root in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"),
                     r"C:\Program Files", r"C:\Program Files (x86)"):
            if not root:
                continue
            for sub in ("", "Google\\Chrome\\Application", "Microsoft\\Edge\\Application",
                        "BraveSoftware\\Brave-Browser\\Application"):
                p = os.path.join(root, sub, name)
                if os.path.exists(p):
                    return p
    return None


def _close_existing_ui():
    """Ferme proprement (WM_CLOSE) toute fenetre Gaia deja ouverte (par titre).
    Opera/Chrome a instance unique : on cherche par le titre de la page, pas
    par PID (le nouveau process meurt redirige vers l'instance existante)."""
    targets = []
    def _enum(h, _):
        try:
            if win32gui.IsWindowVisible(h):
                t = win32gui.GetWindowText(h)
                if "gaia-supervisor" in t.lower():
                    targets.append(h)
        except Exception:
            pass
    try:
        win32gui.EnumWindows(_enum, None)
    except Exception:
        pass
    for h in targets:
        try:
            win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
        except Exception:
            pass
    try:
        if os.path.exists(_UI_STATE):
            os.remove(_UI_STATE)
    except Exception:
        pass


def _windows_gone(timeout=4.0):
    """Attend que toutes les fenetres Gaia soient fermees (WM_CLOSE async)."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        found = False
        def _enum(h, _):
            nonlocal found
            try:
                if win32gui.IsWindowVisible(h):
                    t = win32gui.GetWindowText(h)
                    if "gaia-supervisor" in t.lower():
                        found = True
            except Exception:
                pass
        try:
            win32gui.EnumWindows(_enum, None)
        except Exception:
            pass
        if not found:
            return True
        time.sleep(0.4)
    return False


def _trace_window():
    """Retrouve le hwnd de la fenetre Gaia par titre (Opera GX lent) et
    retourne le hwnd ou None. Bloquant ~8s max."""
    deadline = time.time() + 8
    while time.time() < deadline:
        newest = None
        def _enum2(h, _):
            nonlocal newest
            try:
                if win32gui.IsWindowVisible(h):
                    t = win32gui.GetWindowText(h)
                    if "gaia-supervisor" in t.lower():
                        newest = h
            except Exception:
                pass
        try:
            win32gui.EnumWindows(_enum2, None)
        except Exception:
            pass
        if newest is not None:
            return newest
        time.sleep(0.5)
    return None


def _open_ui_new_window():
    """Ouvre Gaia dans une NOUVELLE fenetre du navigateur et ferme l'ancienne
    (dedoublonnage strict : on attend la fermeture avant de rouvrir, donc une
    seule fenetre Gaia a la fois, la plus recente). Trace le hwnd (atomique)."""
    # 1) fermer les fenetres Gaia deja ouvertes (celle en trop)
    _close_existing_ui()
    # 2) attendre la fermeture reelle (WM_CLOSE async sous Opera)
    _windows_gone(timeout=4.0)
    # 3) lancer une nouvelle fenetre
    exe = _detect_browser_exe()
    try:
        if exe and os.path.exists(exe):
            _sp.Popen([exe, "--new-window", URL],
                      stdout=_sp.DEVNULL, stderr=_sp.DEVNULL,
                      creationflags=0x08000000)
        else:
            import webbrowser
            webbrowser.open(URL, new=1, autoraise=True)
    except Exception:
        try:
            os.startfile(URL)
        except Exception:
            pass
    # 4) tracer le hwnd (bloquant, Opera lent) + ecriture atomique
    hwnd = _trace_window()
    try:
        tmp = _UI_STATE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"hwnd": hwnd, "opened_at": time.time()}, f)
        os.replace(tmp, _UI_STATE)
    except Exception:
        pass


def _open_ui(icon=None, item=None):
    _open_ui_new_window()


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
        # un lanceur tourne deja -> on ouvre juste l'UI (nouvelle fenetre, dedoublonnee) et on sort
        try:
            _open_ui_new_window()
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
