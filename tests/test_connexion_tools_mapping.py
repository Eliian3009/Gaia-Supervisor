"""Test de garde-fou : tous les outils invoques par les panneaux Connexion
sont resolus par le ToolRegistry/fallback (apps/base._FALLBACKS).

Principe SOLID-O (Open/Closed) + KISS : si quelqu'un ajoute un outil dans un
panneau sans l'enregistrer dans _FALLBACKS, CE test devient RED -> on corrige
le mapping. Pas besoin de modifier le panel.

RED initial : les outils scan/connected_devices/intrusions/flash_firmware
n'etaient PAS dans _FALLBACKS -> test echouait. GREEN apres ajout mapping.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "core"), str(ROOT / "modules")):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)
os.environ.pop("GAIA_BASE", None)
import logging
logging.getLogger("gaia.tool").setLevel(logging.CRITICAL)

import apps.base as B

# Outils referenceables par le panneau Connexion (boutons/actions)
CONNEXION_TOOLS = [
    "wifi_scan", "wifi_status", "wifi_connect", "wifi_disconnect",
    "bt_scan", "bt_status", "bt_pair", "bt_connect", "bt_disconnect", "bt_sync",
    "scan", "connected_devices", "intrusions",
    "list_cameras", "flash_firmware",
]


def test_connexion_tools_resolved():
    """Chaque outil invoque par le panneau doit etre resolu (pas tool_not_found).

    On passe des args factices pour les outils les exigeant (wifi_connect
    requiert ssid) — on teste la RESOLUTION du mapping, pas l'execution reseau.
    """
    args = {
        "wifi_connect": {"ssid": "x", "password": ""},
        "wifi_disconnect": {},
        "bt_pair": {"address": "x"},
        "bt_connect": {"address": "x"},
        "bt_disconnect": {"address": "x"},
        "flash_firmware": {"camera_index": 0, "firmware": "x"},
    }
    failed = []
    for tool in CONNEXION_TOOLS:
        res = B._call_module_fallback(tool, **args.get(tool, {}))
        if not isinstance(res, dict) or res.get("code") == "tool_not_found":
            failed.append(tool)
    assert not failed, f"Outils Connexion non resolus: {failed}"


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-v"]))
