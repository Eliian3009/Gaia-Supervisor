"""env_guard.py - Garde-fou d'environnement pour Gaia-Supervisor.

M0 (consolidation) : neutralise la fuite cv2 5.0 issue du venv Hermes quand on
lance supervisor.py depuis un interpreteur "tiers" (le venv Hermes exporte
PYTHONPATH et pollue cv2 -> face_engine casse). Sur Windows on force le venv
Gaia propre (D:\\Gaia\\.venv). Sur Linux/cloud/SIM on avertit sans exit.

Usage (TOUT PREMIER import, avant cv2/face_engine) :
    import bootstrap
    import core.env_guard as env_guard
    env_guard.ensure_gaia_runtime()

Trust=0 : pas d'ecriture disque, pas d'effet de bord hors process courant.
Offline, sans appel externe.
"""
import os
import sys
from pathlib import Path

# Venv de reference (venv Gaia, cv2 4.9 contrib) — Windows mini-PC / PC Puissance.
# Dérivé de GAIA_BASE (env) ou du lecteur système : AUCUN chemin en dur (NORME).
def _gaia_base() -> str:
    env = os.environ.get("GAIA_BASE")
    if env:
        return str(Path(env).expanduser().resolve())
    drive = os.environ.get("SystemDrive", "C:")
    return str(Path(drive) / "Gaia")

GAIA_VENV = os.path.join(_gaia_base(), ".venv")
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


def _is_windows_native() -> bool:
    return sys.platform.startswith("win")


def _sim_or_cloud() -> bool:
    """Linux/cloud/dev : pas d'exit hard pour cv2."""
    if os.environ.get("GAIA_ALLOW_SIM", "").strip() in ("1", "true", "yes"):
        return True
    if os.environ.get("GAIA_ENV", "").strip().lower() in ("cloud", "linux", "ci"):
        return True
    if not _is_windows_native():
        return True
    return False


def _recommend_restart():
    """Affiche la commande de lancement propre (venv Gaia, PYTHONPATH vide)."""
    gaia_py = os.path.join(GAIA_VENV, "Scripts", "python.exe")
    return (
        f'  lance avec le venv Gaia :\n'
        f'    "{gaia_py}" supervisor.py\n'
        f'  ou (PYTHONPATH vide) :\n'
        f'    set PYTHONPATH=\n'
        f'    "{gaia_py}" supervisor.py'
    )


def ensure_gaia_runtime(exit_on_bad_cv2=True):
    """Assure un runtime cv2 4.9 quand c'est pertinent (Windows vision).

    - Linux / GAIA_ALLOW_SIM / GAIA_ENV=cloud : warn + continue (pas d'exit).
    - Windows + PYTHONPATH pollué / cv2 != 4.9 : exit(2) si exit_on_bad_cv2.
    """
    cur = _cv2_version()
    if cur.startswith(EXPECTED_CV2):
        return True  # deja bon

    # Cloud / Linux / SIM : la vision n'est pas bloquante.
    if _sim_or_cloud():
        print(
            f"[env_guard] cv2 {cur or 'absent'} (attendu {EXPECTED_CV2}.x) — "
            "mode SIM/Linux: warn only, continue."
        )
        return False

    polluted = bool(os.environ.get("PYTHONPATH", "").strip())
    if polluted and not _running_in_gaia_venv():
        print("[env_guard] PYTHONPATH non vide detecte -> fuite cv2 probable.")
        print("[env_guard] On vide PYTHONPATH et on relance dans le venv Gaia.")
        print(_recommend_restart())
        if exit_on_bad_cv2:
            os.environ.pop("PYTHONPATH", None)
            sys.exit(2)
        return False

    print(f"[env_guard] cv2 {cur or 'absent'} incompatible (attendu {EXPECTED_CV2}.x).")
    print(_recommend_restart())
    if exit_on_bad_cv2:
        sys.exit(2)
    return False
