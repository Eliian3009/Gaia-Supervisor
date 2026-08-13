#!/usr/bin/env python3
"""Vérifie que CE PC tourne en mode 100%% réel (pas SIM).

Usage (Windows Mini-PC / PC Puissance) :
    python scripts\\verify_real_pc.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

os.environ.setdefault("GAIA_BASE", str(ROOT))

from core.gaia_real_env import apply_real_backends


def main() -> int:
    st = apply_real_backends(force=True)
    print("=== Gaia-Opal — vérification PC réel ===")
    print(f"GAIA_BASE     : {os.environ.get('GAIA_BASE')}")
    print(f"GAIA_SIM      : {os.environ.get('GAIA_SIM') or '(vide)'}")
    print(f"GAIA_ALLOW_SIM: {os.environ.get('GAIA_ALLOW_SIM') or '(vide)'}")
    for k in (
        "GAIA_CRG_BACKEND", "GAIA_OPENSHIP_BACKEND", "GAIA_RUVIEW_BACKEND",
        "GAIA_WORLDMONITOR_BACKEND", "GAIA_ORCA_BACKEND",
        "GAIA_NET_BACKEND", "GAIA_BT_BACKEND",
    ):
        print(f"{k:28}: {os.environ.get(k, '-')}")
    net = st.get("network") or st
    print(f"Réseau BT/Wi-Fi backend : {net.get('backend', st.get('backend', '?'))}")
    print(f"Matériel détecté        : {net.get('hardware_detected', '?')}")

    from modules.network_devices import wifi_scan
    from modules.bluetooth_devices import bt_scan

    w = wifi_scan()
    b = bt_scan()
    print(f"wifi_scan                 : ok={w.get('ok')} backend={w.get('backend')}")
    print(f"bt_scan                   : ok={b.get('ok')} backend={b.get('backend')}")

    bad = []
    if os.environ.get("GAIA_SIM"):
        bad.append("GAIA_SIM encore défini")
    if w.get("backend") == "sim" or b.get("backend") == "sim":
        bad.append("Wi-Fi/BT en sim — retire GAIA_ALLOW_SIM")
    if bad:
        print("\n❌ ÉCHEC:", "; ".join(bad))
        return 1
    print("\n✅ PC en mode réel")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
