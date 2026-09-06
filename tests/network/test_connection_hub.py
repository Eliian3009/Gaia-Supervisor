"""Tests TDD du panneau Connexion (Red -> Green -> Refactor).

Cycle :
  RED   : ces tests echouent tant que les modules source des outils
          (usb_watch, network_devices, bluetooth_devices, cam_ext) manquent.
  GREEN : on cree les modules manquants (wrappers PowerShell reels Windows).
  REFACTOR : panel Connexion delegue au ToolRegistry de façon tolérante.

Principe : on teste le COMPORTEMENT (le fallback resout + execute), pas
l'implémentation. Les outils wifi_scan/bt_scan/list_cameras existent deja
(ok=True) ; on vise scan/connected_devices/intrusions/usb_watch/cam_ext.
"""
import sys, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT/"core"), str(ROOT/"modules")):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)
os.environ.pop("GAIA_BASE", None)
os.environ["GAIA_TEST_MODE"] = "1"
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"
import logging
logging.getLogger("gaia.tool").setLevel(logging.CRITICAL)

import apps.base as B


def _call(tool):
    return B._call_module_fallback(tool)


def test_wifi_scan_resolves():
    # Comportement attendu : wifi_scan doit resoudre + executer (ok=True ou
    # err technique, mais PAS "outil inconnu").
    res = _call("wifi_scan")
    assert isinstance(res, dict) and "ok" in res
    assert res.get("code") != "tool_not_found", f"wifi_scan non resolu: {res}"


def test_bt_scan_resolves():
    res = _call("bt_scan")
    assert isinstance(res, dict) and "ok" in res
    assert res.get("code") != "tool_not_found", f"bt_scan non resolu: {res}"


def test_usb_scan_resolves():
    # RED actuel : "outil 'scan' inconnu" -> doit devenir resolu (ok ou err tech).
    res = _call("scan")
    assert isinstance(res, dict) and "ok" in res
    assert res.get("code") != "tool_not_found", f"scan (usb_watch) non resolu: {res}"


def test_connected_devices_resolves():
    res = _call("connected_devices")
    assert isinstance(res, dict) and "ok" in res
    assert res.get("code") != "tool_not_found", f"connected_devices non resolu: {res}"


def test_intrusions_resolves():
    res = _call("intrusions")
    assert isinstance(res, dict) and "ok" in res
    assert res.get("code") != "tool_not_found", f"intrusions non resolu: {res}"


def test_list_cameras_resolves():
    res = _call("list_cameras")
    assert isinstance(res, dict) and "ok" in res
    assert res.get("code") != "tool_not_found", f"list_cameras non resolu: {res}"


def test_panel_helpers_exist():
    # Refactor cible : le panel doit exposer des helpers tolerants.
    from apps.connection_hub.panel import build_panel
    assert callable(build_panel)


if __name__ == "__main__":
    import pytest
    raise SystemExit(pytest.main([__file__, "-v"]))
