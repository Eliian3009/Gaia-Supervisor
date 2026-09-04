"""Profils de déploiement Gaia sans modifier la topologie canonique.

Les profils pilotent les capacités et surfaces actives. Seuls ``windows`` et
``minipc`` représentent les deux nœuds physiques du ``NodeRegistry``. Les
profils ``tablet``, ``mobile`` et ``omarchy`` restent des clients ou des
contextes isolés et portent donc ``register_as_node=False``.
"""
from __future__ import annotations

import os
import platform
from typing import Any


PROFILES = frozenset({"windows", "minipc", "tablet", "mobile", "omarchy"})

_PROFILE_OVERRIDES: dict[str, dict[str, Any]] = {
    "windows": {
        "device_profile": "windows",
        "node_kind": "canonical",
        "register_as_node": True,
        "self_name": "pc-puissance",
        "self_role": "compute",
        "ui_mode": "novice",
        "mobile_allowed": True,
    },
    "minipc": {
        "device_profile": "minipc",
        "node_kind": "canonical",
        "register_as_node": True,
        "self_name": "mini-pc",
        "self_role": "head",
        "ui_mode": "expert",
        "mobile_allowed": False,
    },
    "tablet": {
        "device_profile": "tablet",
        "node_kind": "client",
        "register_as_node": False,
        "self_name": "tablet-client",
        "self_role": "client",
        "ui_mode": "novice",
        "mobile_allowed": True,
    },
    "mobile": {
        "device_profile": "mobile",
        "node_kind": "client",
        "register_as_node": False,
        "self_name": "mobile-client",
        "self_role": "client",
        "ui_mode": "novice",
        "mobile_allowed": True,
    },
    "omarchy": {
        "device_profile": "omarchy",
        "node_kind": "isolated",
        "register_as_node": False,
        "self_name": "omarchy-environment",
        "self_role": "service",
        "ui_mode": "expert",
        "mobile_allowed": False,
    },
}


def resolve_profile(requested: str | None = "auto") -> str:
    """Résout un profil explicite, environnemental ou adapté à l’OS.

    L’ordre est : argument explicite, ``GAIA_DEVICE_PROFILE``, configuration
    Gaia, puis OS hôte. Une valeur inconnue lève ``ValueError`` afin d’éviter
    un profil implicite dangereux.
    """
    candidate = str(requested or "auto").strip().lower()
    if candidate != "auto":
        if candidate not in PROFILES:
            raise ValueError(f"profil Gaia inconnu : {candidate}")
        return candidate

    env_profile = os.environ.get("GAIA_DEVICE_PROFILE", "").strip().lower()
    if env_profile:
        if env_profile not in PROFILES:
            raise ValueError(f"profil Gaia inconnu : {env_profile}")
        return env_profile

    try:
        from core.gaia_common import cfg

        configured = str(cfg("device_profile", "auto") or "auto").strip().lower()
        if configured != "auto":
            if configured not in PROFILES:
                raise ValueError(f"profil Gaia inconnu : {configured}")
            return configured
    except ImportError:
        pass

    return "windows" if platform.system().lower() == "windows" else "minipc"


def profile_overrides(profile: str | None = "auto") -> dict[str, Any]:
    """Retourne une copie des overrides runtime du profil résolu."""
    resolved = resolve_profile(profile)
    return dict(_PROFILE_OVERRIDES[resolved])
