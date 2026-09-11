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

NETSH_NETWORKS_FR = """
Nom de l'interface : Wi-Fi
SSID 1 : LiveBox_FR
    Type de réseau            : Infrastructure
    Authentification          : WPA2-Personnel
    BSSID 1                   : aa:bb:cc:dd:ee:ff
         Signal               : 72 %
         Canal                : 36
SSID 2 : Freebox
    Authentification          : WPA3-Personnel
    BSSID 1                   : 11:22:33:44:55:66
         Signal               : 55 %
         Canal                : 11
"""

NETSH_PROFILES_FR = """
Profils sur l'interface Wi-Fi :

Profils utilisateur
-------------
    Tous les profils utilisateur     : Ancien_Profil
    Tous les profils utilisateur     : Box_Maison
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


def test_parse_wifi_networks_french_live():
    from modules.network_control import parse_wifi_networks

    nets = parse_wifi_networks(NETSH_NETWORKS_FR)
    assert [n["ssid"] for n in nets] == ["LiveBox_FR", "Freebox"]
    assert nets[0]["auth"] == "WPA2-Personnel"
    assert nets[0]["channel"] == "36"
    assert nets[0]["signal"] == "72 %"
    assert nets[1]["auth"] == "WPA3-Personnel"
    assert nets[1]["channel"] == "11"


def test_parse_wifi_profiles_french():
    from modules.network_control import parse_wifi_profiles

    profiles = parse_wifi_profiles(NETSH_PROFILES_FR)
    assert [p["ssid"] for p in profiles] == ["Ancien_Profil", "Box_Maison"]
    assert all(p.get("source") == "profile" for p in profiles)


def test_wifi_scan_prefers_french_live_over_profiles(monkeypatch):
    import modules.network_control as nc

    def fake_run(cmd, timeout=15):
        if "show networks" in cmd:
            return 0, NETSH_NETWORKS_FR, ""
        if "show profiles" in cmd:
            return 0, NETSH_PROFILES_FR, ""
        return 1, "", "unexpected"

    monkeypatch.setattr(nc, "run_cmd", fake_run)
    result = nc.wifi_scan()
    assert [r["ssid"] for r in result] == ["LiveBox_FR", "Freebox"]
    assert all(r.get("source") != "profile" for r in result)


def test_validate_wifi_ssid_rejects_control_and_oversize():
    from modules.network_control import validate_wifi_ssid

    assert validate_wifi_ssid("Box_Maison") == "Box_Maison"
    assert validate_wifi_ssid("  Box_Maison  ") == "Box_Maison"
    assert validate_wifi_ssid("") is None
    assert validate_wifi_ssid("Box\nnetsh wlan delete profile name=x") is None
    assert validate_wifi_ssid("Box\x00hidden") is None
    assert validate_wifi_ssid("A" * 33) is None


def test_wifi_connect_rejects_newline_ssid_without_running(monkeypatch):
    import modules.network_control as nc

    calls: list = []
    monkeypatch.setattr(nc, "run_cmd", lambda cmd, timeout=15: calls.append(("cmd", cmd)) or (0, "", ""))
    monkeypatch.setattr(nc, "run_argv", lambda args, timeout=15: calls.append(("argv", args)) or (0, "", ""))
    ok, msg = nc.wifi_connect('Box" & echo pwned\nwhoami', "pwd")
    assert ok is False
    assert "SSID" in msg
    assert calls == []


def test_wifi_connect_passes_ssid_as_argv_not_shell(monkeypatch):
    import modules.network_control as nc

    shell_calls: list[str] = []
    argv_calls: list[list[str]] = []
    monkeypatch.setattr(nc, "run_cmd", lambda cmd, timeout=15: shell_calls.append(cmd) or (0, "", ""))
    monkeypatch.setattr(nc, "run_argv", lambda args, timeout=15: argv_calls.append(list(args)) or (0, "", ""))

    ok, msg = nc.wifi_connect('Cafe "A&B"', "p&ss")
    assert ok is True, msg
    assert shell_calls == []
    connect = [a for a in argv_calls if len(a) >= 3 and a[2] == "connect"]
    assert connect, argv_calls
    assert connect[0] == ["netsh", "wlan", "connect", 'name=Cafe "A&B"']
    add = [a for a in argv_calls if len(a) >= 3 and a[2] == "add"]
    assert add and add[0][:4] == ["netsh", "wlan", "add", "profile"]
    assert add[0][4].startswith("filename=")


def test_wifi_connect_xml_escapes_ssid_and_password(monkeypatch):
    import tempfile
    import modules.network_control as nc

    written: list[str] = []
    real_ntf = tempfile.NamedTemporaryFile

    def capture(*args, **kwargs):
        handle = real_ntf(*args, **kwargs)
        orig = handle.write

        def write(data):
            written.append(data if isinstance(data, str) else data.decode("utf-8"))
            return orig(data)

        handle.write = write
        return handle

    monkeypatch.setattr(tempfile, "NamedTemporaryFile", capture)
    monkeypatch.setattr(nc, "run_argv", lambda args, timeout=15: (0, "", ""))
    monkeypatch.setattr(nc, "run_cmd", lambda cmd, timeout=15: (0, "", ""))

    ok, _msg = nc.wifi_connect("A&B<C>", "p&wd<x>")
    assert ok is True
    blob = "".join(written)
    assert "A&amp;B&lt;C&gt;" in blob
    assert "p&amp;wd&lt;x&gt;" in blob
    assert "<name>A&B<C></name>" not in blob
