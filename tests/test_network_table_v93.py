"""Tableaux Réseau v9.3 : fallback profils WiFi + table interactive."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

NETSH_NETWORKS = """
Interface name : Wi-Fi
SSID 1 : Box_Maison
    Network type            : Infrastructure
    Authentication          : WPA2-Personal
    BSSID 1                 : aa:bb:cc:dd:ee:ff
         Signal             : 80%
         Channel            : 6
SSID 2 : Guest
    Authentication          : Open
    BSSID 1                 : 11:22:33:44:55:66
         Signal             : 40%
         Channel            : 11
"""

NETSH_PROFILES = """
Profiles on interface Wi-Fi:

User profiles
-------------
    All User Profile     : Box_Maison
    All User Profile     : iPhone_Julien
    All User Profile     : Fibre_Bureau
    All User Profile     : Invites
"""


def test_parse_wifi_networks_extracts_ssids():
    from modules.network_control import parse_wifi_networks

    nets = parse_wifi_networks(NETSH_NETWORKS)
    assert [n["ssid"] for n in nets] == ["Box_Maison", "Guest"]
    assert nets[0]["signal"] == "80%"
    assert nets[0]["channel"] == "6"


def test_parse_wifi_profiles_extracts_saved():
    from modules.network_control import parse_wifi_profiles

    profiles = parse_wifi_profiles(NETSH_PROFILES)
    assert [p["ssid"] for p in profiles] == [
        "Box_Maison",
        "iPhone_Julien",
        "Fibre_Bureau",
        "Invites",
    ]
    assert all(p.get("source") == "profile" for p in profiles)


def test_wifi_scan_falls_back_to_profiles_when_live_empty(monkeypatch):
    import modules.network_control as nc

    calls = []

    def fake_run(cmd, timeout=15):
        calls.append(cmd)
        if "show networks" in cmd:
            return 0, "There is no data.", ""
        if "show profiles" in cmd:
            return 0, NETSH_PROFILES, ""
        return 1, "", "unexpected"

    monkeypatch.setattr(nc, "run_cmd", fake_run)
    result = nc.wifi_scan()
    assert [r["ssid"] for r in result] == [
        "Box_Maison",
        "iPhone_Julien",
        "Fibre_Bureau",
        "Invites",
    ]
    assert any("show profiles" in c for c in calls)


def test_wifi_scan_empty_reason_when_no_profiles(monkeypatch):
    import modules.network_control as nc

    def fake_run(cmd, timeout=15):
        return 1, "", "access denied"

    monkeypatch.setattr(nc, "run_cmd", fake_run)
    result = nc.wifi_scan()
    assert len(result) == 1
    assert result[0].get("_empty_reason")


def test_wifi_profiles_public_helper(monkeypatch):
    import modules.network_control as nc

    monkeypatch.setattr(nc, "run_cmd", lambda cmd, timeout=15: (0, NETSH_PROFILES, ""))
    assert len(nc.wifi_profiles()) == 4
