"""Préférences backend réseau / Bluetooth — 100 % réel par défaut.

Trust=0 : pas de données fictives sauf opt-in explicite GAIA_ALLOW_SIM=1 (dev/CI).
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

import gaia_common as gc

_PREF_FILE = Path(gc.cfg("base", str(Path(__file__).resolve().parent.parent))) / "state" / "network_backend_pref.json"


def sim_allowed() -> bool:
    """SIM réservé aux tests dev — jamais activé automatiquement."""
    return os.environ.get("GAIA_ALLOW_SIM", "").strip().lower() in ("1", "true", "yes")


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
    """True uniquement si GAIA_ALLOW_SIM=1 ou préférence legacy simulation=true + allow."""
    if not sim_allowed():
        return False
    env = os.environ.get("GAIA_NET_BACKEND", "").strip().lower()
    if env in ("sim", "simulation"):
        return True
    pref = _load()
    return bool(pref.get("simulation"))


def set_simulation_mode(enabled: bool) -> None:
    """Déprécié — préférer matériel réel. N'agit que si GAIA_ALLOW_SIM=1."""
    if enabled and not sim_allowed():
        enabled = False
    data = _load()
    data["simulation"] = bool(enabled)
    _save(data)
    apply_backend_env()


def hardware_detected() -> bool:
    """Heuristique rapide : netsh wlan disponible sur Windows."""
    if os.name != "nt":
        return False
    return bool(shutil.which("netsh"))


def default_simulation_if_no_hardware() -> bool:
    """Toujours False — plus de SIM auto au boot."""
    return False


def apply_backend_env() -> str:
    """Applique GAIA_NET_BACKEND / GAIA_BT_BACKEND — réel d'abord."""
    if hardware_detected():
        backend = "windows"
    elif simulation_mode():
        backend = "sim"
    else:
        backend = "unavailable"
    os.environ["GAIA_NET_BACKEND"] = backend
    os.environ["GAIA_BT_BACKEND"] = backend
    return backend


def status() -> dict:
    return gc.ok(
        backend=apply_backend_env(),
        hardware_detected=hardware_detected(),
        sim_allowed=sim_allowed(),
        simulation_mode=simulation_mode(),
    )
