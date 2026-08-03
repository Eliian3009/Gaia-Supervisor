"""Tests legers Wi-Fi/Bluetooth en backend simulation (Trust=0 + jetons).

Runnable:
    python tests/test_network_bt_sim.py
ou via pytest.
"""
import os
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "core"))
sys.path.insert(0, str(BASE / "modules"))

_TMP = tempfile.TemporaryDirectory(prefix="gaia-net-bt-")
os.environ["GAIA_BASE"] = _TMP.name
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"

import bluetooth_devices as bt
import network_devices as nd
from core.confirm_tokens import issue_token


def _assert_ok(result, label):
    assert isinstance(result, dict), f"{label}: result is not a dict"
    assert result.get("ok") is True, f"{label}: {result}"


def test_wifi_bt_sim_flow():
    scan = nd.wifi_scan()
    _assert_ok(scan, "wifi_scan")
    assert scan["backend"] == "sim"
    assert scan["count"] > 0

    wpa_ssid = next(
        n["ssid"]
        for n in scan["networks"]
        if "wpa" in (n.get("auth", "") + n.get("security", "")).lower()
    )
    needs_password = nd.wifi_connect(wpa_ssid)
    assert needs_password.get("ok") is False
    assert needs_password.get("needs_confirm") is True
    assert "warning" in needs_password

    # Trust=0 : force sans jeton → bloqué
    blocked = nd.wifi_connect(wpa_ssid, force=True)
    assert blocked.get("ok") is False
    assert blocked.get("code") == "needs_confirm_token"

    tok = issue_token("wifi_force", wpa_ssid)
    forced = nd.wifi_connect(wpa_ssid, force=True, confirm_token=tok)
    _assert_ok(forced, "wifi_connect force+token")
    assert forced["backend"] == "sim"
    assert "warning" in forced

    disconnected = nd.wifi_disconnect()
    _assert_ok(disconnected, "wifi_disconnect")
    assert disconnected["connected"] is False

    bt_scan = bt.bt_scan()
    _assert_ok(bt_scan, "bt_scan")
    assert bt_scan["backend"] == "sim"
    assert bt_scan["count"] > 0

    syncable = next((d for d in bt_scan["devices"] if d.get("sync_supported")), bt_scan["devices"][0])
    addr = syncable["addr"]

    # Trust=0 : force BT sans jeton → bloqué
    blocked_bt = bt.bt_pair(addr, force=True)
    assert blocked_bt.get("ok") is False
    assert blocked_bt.get("code") == "needs_confirm_token"

    tok_pair = issue_token("bt_force", addr)
    _assert_ok(bt.bt_pair(addr, force=True, confirm_token=tok_pair), "bt_pair force+token")
    tok_sync = issue_token("bt_force", addr)
    _assert_ok(bt.bt_sync(addr, force=True, confirm_token=tok_sync), "bt_sync force+token")
    tok_conn = issue_token("bt_force", addr)
    connected = bt.bt_connect(addr, force=True, confirm_token=tok_conn)
    _assert_ok(connected, "bt_connect force+token")
    assert connected["connected"] is True
    tok_disc = issue_token("bt_force", addr)
    disconnected_bt = bt.bt_disconnect(addr, force=True, confirm_token=tok_disc)
    _assert_ok(disconnected_bt, "bt_disconnect force+token")
    assert disconnected_bt["connected"] is False

    # Resolution par nom friendly (TV Verret 65")
    by_name = bt._coerce_addr(name="Verret-TV-65")
    assert by_name and by_name.lower().startswith("65:65")


if __name__ == "__main__":
    test_wifi_bt_sim_flow()
    print("ok - network/bluetooth sim flow")
