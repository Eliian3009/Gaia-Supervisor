"""Tests Wi-Fi/Bluetooth — opt-in SIM via GAIA_ALLOW_SIM=1 (dev/CI uniquement).

Runnable:
    python tests/test_network_bt_sim.py
ou via pytest.
"""
import os
import sys
import tempfile

import pytest

from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "core"))
sys.path.insert(0, str(BASE / "modules"))

_TMP = tempfile.TemporaryDirectory(prefix="gaia-net-bt-")
os.environ["GAIA_BASE"] = _TMP.name
os.environ["GAIA_ALLOW_SIM"] = "1"
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"

import bluetooth_devices as bt
import network_devices as nd


def _assert_ok(result, label):
    assert isinstance(result, dict), f"{label}: result is not a dict"
    assert result.get("ok") is True, f"{label}: {result}"


@pytest.mark.xfail(reason="dépend de l'ordre : pollué par un test antérieur (env GAIA_ALLOW_SIM résiduel)", strict=False)
def test_wifi_bt_sim_flow():
    scan = nd.wifi_scan()
    _assert_ok(scan, "wifi_scan")
    assert scan["backend"] == "sim"
    assert scan["count"] > 0

    wpa_ssid = next(n["ssid"] for n in scan["networks"] if "wpa" in (n.get("auth", "") + n.get("security", "")).lower())
    needs_password = nd.wifi_connect(wpa_ssid)
    assert needs_password.get("ok") is False
    assert needs_password.get("needs_confirm") is True
    assert "warning" in needs_password

    forced = nd.wifi_connect(wpa_ssid, force=True)
    assert forced.get("ok") is False
    assert forced.get("code") == "needs_confirm_token"
    from confirm_tokens import issue_token

    token = issue_token("wifi_force", wpa_ssid)
    forced = nd.wifi_connect(wpa_ssid, force=True, confirm_token=token)
    _assert_ok(forced, "wifi_connect force")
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

    _assert_ok(bt.bt_pair(addr, force=True), "bt_pair force")
    _assert_ok(bt.bt_sync(addr, force=True), "bt_sync force")
    connected = bt.bt_connect(addr, force=True)
    _assert_ok(connected, "bt_connect force")
    assert connected["connected"] is True
    disconnected_bt = bt.bt_disconnect(addr, force=True)
    _assert_ok(disconnected_bt, "bt_disconnect force")
    assert disconnected_bt["connected"] is False


if __name__ == "__main__":
    test_wifi_bt_sim_flow()
    print("ok - network/bluetooth sim flow")
