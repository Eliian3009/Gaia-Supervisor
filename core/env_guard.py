"""env_guard.py - Garde-fou d'environnement pour Gaia-Supervisor.

M0 (consolidation) : neutralise la fuite cv2 5.0 issue du venv Hermes quand on
lance supervisor.py depuis un interpreteur "tiers" (le venv Hermes exporte
PYTHONPATH et pollue cv2 -> face_engine casse). On force le venv Gaia propre
(D:\\Gaia\\.venv) en vidant PYTHONPATH, et on bloque un cv2 != 4.9.

Usage (TOUT PREMIER import, avant cv2/face_engine) :
    import bootstrap
    import core.env_guard as env_guard
    env_guard.ensure_gaia_runtime()   # decide reload ou exit

Trust=0 : pas d'ecriture disque, pas d'effet de bord hors process courant.
Offline, sans appel externe.
"""
import os
import sys

# Venv de reference (venv Gaia, cv2 4.9 contrib).
GAIA_VENV = r"D:\Gaia\.venv"
EXPECTED_CV2 = "4.9"  # prefix de version cv2 supportee (opencv-contrib 4.9.0.80)


def _cv2_version():
    """Retourne 'X.Y' du cv2 actuellement resoluble, ou '' si absent."""
    try:
        import cv2
        return ".".join(str(cv2.__version__).split(".")[:2])
    except Exception:
        return ""


def _running_in_gaia_venv():
    """Vrai si l'executable python courant appartient au venv Gaia."""
    exe = sys.executable or ""
    return exe.replace("\\", "/").lower().startswith(GAIA_VENV.replace("\\", "/").lower())


def _recommend_restart():
    """Affiche la commande de lancement propre (venv Gaia, PYTHONPATH vide)."""
    return (
        f'  lance avec le venv Gaia :\n'
        f'    "D:\\Gaia\\.venv\\Scripts\\python.exe" supervisor.py\n'
        f'  ou (PYTHONPATH vide) :\n'
        f'    set PYTHONPATH=\n'
        f'    "D:\\Gaia\\.venv\\Scripts\\python.exe" supervisor.py'
    )


def ensure_gaia_runtime(exit_on_bad_cv2=True):
    """Assure un runtime cv2 4.9.

    - Si PYTHONPATH est non vide ET que cv2 resolu != 4.9 -> on le vide et on
      propose de relancer (car vider PYTHONPATH ne suffit pas a chaud : cv2 est
      deja importe). On exit() pour forcer un relaunch propre.
    - Si deja cv2 4.9 -> OK, rien ne bouge.
    - Sinon (cv2 5.0 etc. deja charge) -> message + exit() sauf si
      exit_on_bad_cv2=False (mode tolerant pour les imports de test).

    Contexte PyInstaller (sys.frozen) : l'EXE bundle deja cv2 4.9 correct et
    n'a ni venv ni PYTHONPATH externe -> on skip la garde (no-op) pour eviter
    un faux positif (sys.executable n'est pas le venv Gaia dans l'EXE).
    """
    if getattr(sys, "frozen", False):
        return True  # EXE PyInstaller : runtime deja fige et coherent

    cur = _cv2_version()
    if cur.startswith(EXPECTED_CV2):
        return True  # deja bon

    polluted = bool(os.environ.get("PYTHONPATH", "").strip())
    if polluted and not _running_in_gaia_venv():
        # Fuite Hermes : on vide PYTHONPATH et on demande un relaunch propre.
        print("[env_guard] PYTHONPATH non vide detecte -> fuite cv2 probable.")
        print("[env_guard] On vide PYTHONPATH et on relance dans le venv Gaia.")
        print(_recommend_restart())
        if exit_on_bad_cv2:
            os.environ.pop("PYTHONPATH", None)
            # On ne peut pas "un-import" cv2 a chaud : on exit pour forcer le
            # relaunch propre (la commande ci-dessus). Pas d'auto-kill.
            sys.exit(2)
        return False

    # cv2 incompatible deja charge (pas de fuite PYTHONPATH detectable).
    print(f"[env_guard] cv2 {cur or 'absent'} incompatible (attendu {EXPECTED_CV2}.x).")
    print(_recommend_restart())
    if exit_on_bad_cv2:
        sys.exit(2)
    return False
