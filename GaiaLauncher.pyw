"""GaiaLauncher.pyw — Lanceur tray pour Gaia-Opal (native).

Ancien comportement (:8001 / supervisor.py) retiré.
Lance `os.py native` → gaia_opal.py. Plus de serveur web.
"""
import os
import sys
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
VENV_PY = r"D:\Gaia\.venv\Scripts\pythonw.exe"
VENV_PY_FALLBACK = r"D:\Gaia\.venv\Scripts\python.exe"
OS_PY = os.path.join(BASE, "os.py")


def _python():
    for cand in (VENV_PY, VENV_PY_FALLBACK, sys.executable):
        if cand and os.path.isfile(cand):
            return cand
    return "python"


def main():
    print("[Gaia] Lanceur :8001 retire — demarrage Opal native (os.py native)")
    py = _python()
    # Detach on Windows
    creationflags = 0
    if sys.platform == "win32":
        creationflags = getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        creationflags |= getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
    subprocess.Popen(
        [py, OS_PY, "native"],
        cwd=BASE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
        close_fds=True,
    )


if __name__ == "__main__":
    main()
