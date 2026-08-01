"""env_guard.py - Garde-fou d'environnement pour Gaia-Supervisor.

M0 (consolidation) : neutralise la fuite cv2 5.0 issue du venv Hermes quand on
lance supervisor.py depuis un interpréteur "tiers" (le venv Hermes exporte
PYTHONPATH et pollue cv2 -> face_engine casse). On force le venv Gaia propre
en vidant PYTHONPATH, et on bloque un cv2 != 4.9.

Usage (TOUT PREMIER import, avant cv2/face_engine) :
    import bootstrap
    import core.env_guard as env_guard
    env_guard.ensure_gaia_runtime()   # decide reload ou exit

Trust=0 : pas d'écriture disque, pas d'effet de bord hors process courant.
Offline, sans appel externe.
"""
import os
import sys
import subprocess
from pathlib import Path
from typing import Optional, Tuple

# ---------------------------------------------------------------------------
# Configuration centralisée (gaia_common.cfg) avec fallbacks sûrs
# ---------------------------------------------------------------------------
try:
    from gaia_common.config import get_config  # type: ignore
    _CFG = get_config()
    _GAIA_VENV_CFG = _CFG.get("paths", {}).get("gaia_venv")
    _EXPECTED_CV2_CFG = _CFG.get("versions", {}).get("opencv", "4.9")
except Exception:
    _CFG = None
    _GAIA_VENV_CFG = None
    _EXPECTED_CV2_CFG = "4.9"

# Fallback via variable d'environnement (utile en CI / dev)
_GAIA_VENV_ENV = os.environ.get("GAIA_VENV_PATH")

# Résolution finale du venv Gaia (Path normalisé, sans trailing slash)
def _resolve_gaia_venv() -> Path:
    """Retourne le chemin du venv Gaia depuis config > env > défaut historique."""
    for candidate in (_GAIA_VENV_CFG, _GAIA_VENV_ENV, r"D:\Gaia\.venv"):
        if candidate:
            p = Path(candidate).expanduser().resolve()
            if p.exists():
                return p
    # Dernier recours : on remonte depuis ce fichier (core/ -> racine -> .venv)
    return Path(__file__).resolve().parents[2] / ".venv"

GAIA_VENV: Path = _resolve_gaia_venv()
EXPECTED_CV2: str = str(_EXPECTED_CV2_CFG).strip()  # ex: "4.9"


# ---------------------------------------------------------------------------
# Helpers internes
# ---------------------------------------------------------------------------
def _parse_version(ver: str) -> Tuple[int, ...]:
    """Convertit '4.9.0.80' -> (4, 9, 0, 80) pour comparaison robuste."""
    return tuple(int(x) for x in ver.split(".") if x.isdigit())


def _cv2_version() -> str:
    """Retourne 'X.Y' du cv2 actuellement résoluble, ou '' si absent."""
    try:
        import cv2
        return ".".join(str(cv2.__version__).split(".")[:2])
    except Exception:
        return ""


def _cv2_full_version() -> str:
    """Retourne la version complète de cv2 (ex: '4.9.0.80') ou ''."""
    try:
        import cv2
        return str(cv2.__version__)
    except Exception:
        return ""


def _running_in_gaia_venv() -> bool:
    """Vrai si l'exécutable Python courant appartient au venv Gaia résolu."""
    # sys.prefix est fiable pour détecter le venv actif (inclut base_prefix si non-venv)
    current_prefix = Path(sys.prefix).resolve()
    return current_prefix == GAIA_VENV.resolve()


def _gaia_python_exe() -> Path:
    """Retourne le chemin de l'exécutable Python du venv Gaia."""
    if sys.platform == "win32":
        return GAIA_VENV / "Scripts" / "python.exe"
    return GAIA_VENV / "bin" / "python"


def _recommend_restart() -> str:
    """Construit la commande de relance propre (venv Gaia, PYTHONPATH vide)."""
    py = _gaia_python_exe()
    script = Path(sys.argv[0]).resolve()
    if sys.platform == "win32":
        return (
            f"  Relance avec le venv Gaia :\n"
            f"    \"{py}\" \"{script}\"\n"
            f"  Ou (PYTHONPATH vide) :\n"
            f"    set PYTHONPATH=\n"
            f"    \"{py}\" \"{script}\""
        )
    return (
        f"  Relance avec le venv Gaia :\n"
        f"    \"{py}\" \"{script}\"\n"
        f"  Ou (PYTHONPATH vide) :\n"
        f"    PYTHONPATH= \"{py}\" \"{script}\""
    )


def _auto_restart_clean() -> None:
    """Tente un re-exec propre dans le venv Gaia avec PYTHONPATH vidé."""
    py = _gaia_python_exe()
    if not py.exists():
        return
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    # On préserve les args d'origine (sys.argv[0] = script, sys.argv[1:] = args)
    try:
        os.execv(str(py), [str(py)] + sys.argv)
    except Exception:
        # Si execv échoue, on laisse la main au caller (exit manuel)
        pass


# ---------------------------------------------------------------------------
# API publique
# ---------------------------------------------------------------------------
def ensure_gaia_runtime(exit_on_bad_cv2: bool = True) -> bool:
    """Assure un runtime cv2 compatible (version attendue : EXPECTED_CV2.x).

    - Si cv2 déjà OK -> retourne True.
    - Si PYTHONPATH pollué et qu'on n'est PAS dans le venv Gaia -> vide PYTHONPATH,
      tente un re-exec propre dans le venv Gaia ; si échec ou exit_on_bad_cv2,
      affiche la commande de relance et exit(2).
    - Si cv2 incompatible déjà chargé (pas de fuite PYTHONPATH detectable) ->
      message + exit(2) sauf si exit_on_bad_cv2=False (mode tolérant tests).

    Returns:
        True si l'environnement est valide, False si invalide mais exit_on_bad_cv2=False.
    """
    cur_short = _cv2_version()
    expected_tuple = _parse_version(EXPECTED_CV2 + ".0")  # (4, 9, 0)

    # Déjà la bonne version majeure.mineure ?
    if cur_short.startswith(EXPECTED_CV2):
        cur_full = _cv2_full_version()
        if _parse_version(cur_full) >= expected_tuple:
            return True  # OK

    # Version incorrecte -> on analyse la cause
    polluted = bool(os.environ.get("PYTHONPATH", "").strip())
    in_gaia_venv = _running_in_gaia_venv()

    if polluted and not in_gaia_venv:
        # Fuite Hermes typique : PYTHONPATH pointe vers le venv Hermes
        print("[env_guard] PYTHONPATH non vide détecté -> fuite cv2 probable (venv tiers).")
        print("[env_guard] Nettoyage PYTHONPATH et tentative de relance dans le venv Gaia...")
        print(_recommend_restart())

        os.environ.pop("PYTHONPATH", None)
        _auto_restart_clean()  # Ne revient pas si succès

        if exit_on_bad_cv2:
            sys.exit(2)
        return False

    # Soit on est déjà dans le venv Gaia mais cv2 est mauvais (install corrompue),
    # soit pas de PYTHONPATH pollué détectable -> on ne peut pas auto-guérir.
    cur_full = _cv2_full_version() or "absent"
    print(f"[env_guard] cv2 {cur_full} incompatible (attendu >={EXPECTED_CV2}.x).")
    print(_recommend_restart())

    if exit_on_bad_cv2:
        sys.exit(2)
    return False


# ---------------------------------------------------------------------------
# Point d'entrée direct (utile pour tests manuels)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Permet : python -m core.env_guard
    ok = ensure_gaia_runtime(exit_on_bad_cv2=False)
    print(f"[env_guard] Runtime OK ? {ok}")
    sys.exit(0 if ok else 1)