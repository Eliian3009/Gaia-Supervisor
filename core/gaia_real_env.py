"""Environnement Gaia 100 % réel — à appeler au boot (Windows / Linux).

Désactive GAIA_SIM legacy et force les backends réels sauf opt-in GAIA_ALLOW_SIM=1.
"""
from __future__ import annotations

import os

_REAL_BACKENDS = {
    "GAIA_CRG_BACKEND": "real",
    "GAIA_OPENSHIP_BACKEND": "real",
    "GAIA_RUVIEW_BACKEND": "real",
    "GAIA_WORLDMONITOR_BACKEND": "real",
    "GAIA_ORCA_BACKEND": "real",
}


def apply_real_backends(*, force: bool = False) -> dict:
    """Applique backends réels. Retourne status réseau (windows/sim/unavailable)."""
    # Legacy cloud/CI — ne plus utiliser GAIA_SIM
    os.environ.pop("GAIA_SIM", None)

    allow_sim = os.environ.get("GAIA_ALLOW_SIM", "").strip().lower() in ("1", "true", "yes")
    if not allow_sim or force:
        for key, val in _REAL_BACKENDS.items():
            if force or not os.environ.get(key):
                os.environ[key] = val
        if not allow_sim:
            os.environ.pop("GAIA_NET_BACKEND", None)
            os.environ.pop("GAIA_BT_BACKEND", None)

    try:
        from core.network_backend_pref import apply_backend_env, status

        backend = apply_backend_env()
        return status() if callable(status) else {"backend": backend}
    except Exception as e:
        return {"ok": False, "error": str(e)[:120]}


def status() -> dict:
    try:
        import gaia_common as gc
        from core.network_backend_pref import status as net_status

        real = apply_real_backends()
        st = net_status()
        return gc.ok(
            real_backends=_REAL_BACKENDS,
            gaia_sim=os.environ.get("GAIA_SIM"),
            gaia_allow_sim=os.environ.get("GAIA_ALLOW_SIM"),
            network=st,
            applied=real,
        )
    except Exception as e:
        return {"ok": False, "error": str(e)[:120]}
