"""Bridge réseau — FFI Rust d'abord, fallback netsh/nmcli, labels FR."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "modules"))


def test_bridge_info_contract():
    from modules.network_control import bridge_info

    info = bridge_info()
    assert info.get("ok") is True
    assert "ffi_available" in info
    assert "lib_name" in info
    assert info["lib_name"] in ("libgaia_network.so", "gaia_network.dll", "libgaia_network.dylib")
    assert "fallback" in info


def test_normalize_wifi_fr_labels():
    from modules.network_control import normalize_wifi_fr

    raw = {
        "ssid": "Freebox-4A04",
        "signal": 78,
        "auth": "WPA2",
        "channel": 11,
        "bssid": "aa:bb:cc:dd:ee:ff",
    }
    out = normalize_wifi_fr(raw, backend="rust")
    assert out["ssid"] == "Freebox-4A04"
    assert out["authentification"] == "WPA2"
    assert out["canal"] == 11
    assert out["signal"] == 78
    assert out["backend"] == "rust"


def test_wifi_scan_live_uses_ffi_when_available():
    from modules import network_control as nc

    ffi_payload = {
        "ok": True,
        "networks": [
            {"ssid": "GaiaHome", "signal": 90, "auth": "WPA2", "channel": 6, "bssid": "11:22:33:44:55:66"}
        ],
    }
    with patch.object(nc, "_ffi_wifi_scan", return_value=ffi_payload):
        report = nc.wifi_scan_live()
    assert report.get("ok") is True
    assert report.get("backend") == "rust"
    assert report["reseaux"][0]["ssid"] == "GaiaHome"
    assert "authentification" in report["reseaux"][0]


def test_wifi_scan_live_fallback_when_ffi_absent():
    from modules import network_control as nc

    fallback_nets = [{"ssid": "Guest-Open", "signal": "64%", "auth": "Open", "channel": "1"}]
    with patch.object(nc, "_ffi_wifi_scan", return_value=None):
        with patch.object(nc, "_wifi_scan_os", return_value=fallback_nets):
            report = nc.wifi_scan_live()
    assert report.get("ok") is True
    assert report.get("backend") in ("netsh", "nmcli", "iw", "powershell", "os", "sim")
    assert report["reseaux"][0]["ssid"] == "Guest-Open"


def test_parse_netsh_fr_and_en():
    from modules.network_control import parse_netsh_networks

    sample = """
SSID 1 : Maison
    Authentification : WPA2-Personal
    Signal : 80%
    Canal : 6
SSID 2 : Office
    Authentication : WPA3-Personal
    Signal : 40%
    Channel : 36
"""
    nets = parse_netsh_networks(sample)
    assert len(nets) == 2
    assert nets[0]["ssid"] == "Maison"
    assert "WPA2" in nets[0]["auth"]
    assert nets[1]["ssid"] == "Office"
