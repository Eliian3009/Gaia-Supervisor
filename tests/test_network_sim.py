#!/usr/bin/env python3
"""tests/test_network_sim.py — validation Wi‑Fi / BT en mode SIMULATION.

Usage:
  GAIA_NET_SIM=1 python3 tests/test_network_sim.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "modules"))

os.environ["GAIA_NET_SIM"] = "1"

# reset state
state = ROOT / "state"
for f in ("network_sim.json", "bluetooth_sim.json"):
    p = state / f
    if p.exists():
        p.unlink()

import network_devices as net
import bluetooth_devices as bt

PASS = 0
FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {name}" + (f" — {detail}" if detail else ""))
    else:
        FAIL += 1
        print(f"  FAIL  {name}" + (f" — {detail}" if detail else ""))


def main():
    print("== Wi‑Fi SIM ==")
    check("use_simulation", net.use_simulation() is True)
    scan = net.wifi_scan()
    check("wifi_scan ok", scan.get("ok") is True, f"n={scan.get('count')}")
    check("wifi_scan >=1", (scan.get("count") or 0) >= 1)
    nets = scan.get("networks") or []
    ssids = [n["ssid"] for n in nets]
    check("GaiaHome visible", "GaiaHome" in ssids)

    # connect Guest-Cafe (Open) without password
    r = net.wifi_connect("Guest-Cafe")
    check("wifi_connect open", r.get("ok") is True and r.get("connected") is True, str(r)[:80])
    st = net.wifi_status()
    check("wifi_status connected", st.get("ok") is True and st.get("connected") is True,
          f"ssid={st.get('ssid')}")

    # secured without password -> err
    r2 = net.wifi_connect("GaiaHome")
    check("wifi_connect secured needs pwd", r2.get("ok") is False and r2.get("code") == "password_required")

    # force without confirm -> needs_confirm
    r3 = net.wifi_connect("GaiaHome", force=True, confirmed=False)
    check("force sans confirm", r3.get("ok") is False and r3.get("needs_confirm") is True)

    # force + confirm
    r4 = net.wifi_connect("GaiaHome", force=True, confirmed=True)
    check("force + confirm", r4.get("ok") is True and r4.get("forced") is True and r4.get("warning"))

    r5 = net.wifi_disconnect()
    check("wifi_disconnect", r5.get("ok") is True and r5.get("connected") is False)
    st2 = net.wifi_status()
    check("status disconnected", st2.get("connected") is False)

    print("\n== Bluetooth SIM ==")
    check("bt sim", bt.use_simulation() is True)
    bs = bt.bt_status()
    check("bt_status", bs.get("ok") is True)
    scan_bt = bt.bt_scan()
    check("bt_scan >=1", scan_bt.get("ok") and (scan_bt.get("count") or 0) >= 1,
          f"n={scan_bt.get('count')}")
    addr = (scan_bt.get("devices") or [{}])[0].get("addr")
    check("bt addr", bool(addr), addr or "")

    # pair force without confirm
    pf = bt.bt_pair(addr, force=True, confirmed=False)
    check("bt_pair needs_confirm", pf.get("needs_confirm") is True)

    pr = bt.bt_pair(addr)
    check("bt_pair", pr.get("ok") is True, str(pr.get("error") or "ok"))
    cr = bt.bt_connect(addr)
    check("bt_connect", cr.get("ok") is True)
    sr = bt.bt_sync(addr)
    check("bt_sync", sr.get("ok") is True or sr.get("code") in ("no_sync", "unsupported"),
          str(sr)[:100])
    dr = bt.bt_disconnect(addr)
    check("bt_disconnect", dr.get("ok") is True)

    print(f"\n== RESULT {PASS} PASS / {FAIL} FAIL ==")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
