"""Préférences backend réseau / Bluetooth (SIM vs matériel réel).

Trust=0 : l'utilisateur choisit explicitement via l'UI ou gaia.json.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import gaia_common as gc

_PREF_FILE = Path(gc.cfg("base", str(Path(__file__).resolve().parent.parent))) / "state" / "network_backend_pref.json"


def _load() -> dict:
    try:
        if _PREF_FILE.exists():
            raw = json.loads(_PREF_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return raw
    except Exception:
        pass
    return {}


def _save(data: dict) -> None:
    _PREF_FILE.parent.mkdir(parents=True, exist_ok=True)
    _PREF_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def simulation_mode() -> bool:
    """True = backend SIM (défaut si matériel absent ou choix utilisateur)."""
    env = os.environ.get("GAIA_NET_BACKEND", "").strip().lower()
    if env in ("sim", "simulation"):
        return True
    if env in ("windows", "win"):
        return False
    pref = _load()
    if "simulation" in pref:
        return bool(pref["simulation"])
    # Auto : SIM sur non-Windows ou si détection matériel échoue
    if os.name != "nt":
        return True
    return bool(pref.get("simulation", False))


def set_simulation_mode(enabled: bool) -> None:
    data = _load()
    data["simulation"] = bool(enabled)
    _save(data)
    os.environ["GAIA_NET_BACKEND"] = "sim" if enabled else "windows"


def hardware_detected() -> bool:
    """Heuristique rapide : netsh wlan disponible sur Windows."""
    if os.name != "nt":
        return False
    import shutil

    return bool(shutil.which("netsh"))


def default_simulation_if_no_hardware() -> bool:
    """Au premier lancement : SIM si pas de netsh."""
    pref = _load()
    if "simulation" in pref:
        return bool(pref["simulation"])
    return not hardware_detected()


def apply_backend_env() -> str:
    """Applique GAIA_NET_BACKEND / GAIA_BT_BACKEND selon préférences."""
    sim = simulation_mode() if "simulation" in _load() else default_simulation_if_no_hardware()
    backend = "sim" if sim else "windows"
    os.environ["GAIA_NET_BACKEND"] = backend
    os.environ["GAIA_BT_BACKEND"] = backend
    return backend
