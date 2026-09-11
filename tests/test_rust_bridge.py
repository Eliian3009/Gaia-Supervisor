"""
tests/test_rust_bridge.py — Tests unitaires pour le bridge Rust FFI.

Valide:
  1. Chargement DLL (is_rust_available)
  2. Parsing JSON des réponses FFI
  3. Fallback Python si DLL absente
  4. API wifi_scan/wifi_status/bt_scan/usb_scan
  5. Contrat API {ok: True/False, ...}
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


class TestRustBridgeDLL:
    """Tests de chargement DLL et disponibilité."""

    def test_is_rust_available_returns_bool(self):
        from modules.gaia_rust_bridge import is_rust_available
        result = is_rust_available()
        assert isinstance(result, bool)

    def test_dll_info_returns_dict(self):
        from modules.gaia_rust_bridge import dll_info
        info = dll_info()
        assert isinstance(info, dict)
        assert "rust_available" in info
        assert "dll_path" in info
        assert "python_fallback" in info

    def test_dll_info_rust_available_is_bool(self):
        from modules.gaia_rust_bridge import dll_info
        info = dll_info()
        assert isinstance(info["rust_available"], bool)

    def test_dll_info_python_fallback_is_bool(self):
        from modules.gaia_rust_bridge import dll_info
        info = dll_info()
        assert isinstance(info["python_fallback"], bool)


class TestRustBridgeWifi:
    """Tests des fonctions Wi-Fi via bridge Rust."""

    def test_wifi_scan_returns_dict(self):
        from modules.gaia_rust_bridge import wifi_scan
        result = wifi_scan()
        assert isinstance(result, dict)

    def test_wifi_scan_has_ok_field(self):
        from modules.gaia_rust_bridge import wifi_scan
        result = wifi_scan()
        assert "ok" in result

    def test_wifi_scan_ok_is_bool(self):
        from modules.gaia_rust_bridge import wifi_scan
        result = wifi_scan()
        assert isinstance(result["ok"], bool)

    def test_wifi_status_returns_dict(self):
        from modules.gaia_rust_bridge import wifi_status
        result = wifi_status()
        assert isinstance(result, dict)

    def test_wifi_status_has_ok_field(self):
        from modules.gaia_rust_bridge import wifi_status
        result = wifi_status()
        assert "ok" in result

    def test_wifi_networks_alias(self):
        from modules.gaia_rust_bridge import wifi_networks, wifi_scan
        r1 = wifi_networks()
        r2 = wifi_scan()
        assert isinstance(r1, dict)
        assert isinstance(r2, dict)

    def test_wifi_connect_invalid_ssid(self):
        from modules.gaia_rust_bridge import wifi_connect
        result = wifi_connect("")
        assert isinstance(result, dict)
        assert result.get("ok") is False

    def test_wifi_disconnect_returns_dict(self):
        from modules.gaia_rust_bridge import wifi_disconnect
        result = wifi_disconnect()
        assert isinstance(result, dict)


class TestRustBridgeBluetooth:
    """Tests des fonctions Bluetooth via bridge Rust."""

    def test_bt_scan_returns_dict(self):
        from modules.gaia_rust_bridge import bt_scan
        result = bt_scan()
        assert isinstance(result, dict)

    def test_bt_scan_has_ok_field(self):
        from modules.gaia_rust_bridge import bt_scan
        result = bt_scan()
        assert "ok" in result

    def test_bt_status_returns_dict(self):
        from modules.gaia_rust_bridge import bt_status
        result = bt_status()
        assert isinstance(result, dict)

    def test_bt_pair_no_addr_returns_error(self):
        from modules.gaia_rust_bridge import bt_pair
        result = bt_pair(None)
        assert isinstance(result, dict)
        assert result.get("ok") is False
        assert "Adresse requise" in result.get("error", "")

    def test_bt_connect_no_addr_returns_error(self):
        from modules.gaia_rust_bridge import bt_connect
        result = bt_connect(None)
        assert isinstance(result, dict)
        assert result.get("ok") is False

    def test_bt_disconnect_returns_dict(self):
        from modules.gaia_rust_bridge import bt_disconnect
        result = bt_disconnect()
        assert isinstance(result, dict)

    def test_bt_sync_no_addr_returns_error(self):
        from modules.gaia_rust_bridge import bt_sync
        result = bt_sync(None)
        assert isinstance(result, dict)
        assert result.get("ok") is False

    def test_bluetooth_devices_alias(self):
        from modules.gaia_rust_bridge import bluetooth_devices, bt_scan
        r1 = bluetooth_devices()
        r2 = bt_scan()
        assert isinstance(r1, dict)
        assert isinstance(r2, dict)


class TestRustBridgeUSB:
    """Tests des fonctions USB via bridge Rust."""

    def test_usb_scan_returns_dict(self):
        from modules.gaia_rust_bridge import usb_scan
        result = usb_scan()
        assert isinstance(result, dict)

    def test_usb_scan_has_ok_field(self):
        from modules.gaia_rust_bridge import usb_scan
        result = usb_scan()
        assert "ok" in result

    def test_scan_alias(self):
        from modules.gaia_rust_bridge import scan, usb_scan
        r1 = scan()
        r2 = usb_scan()
        assert isinstance(r1, dict)
        assert isinstance(r2, dict)

    def test_connected_devices_returns_list(self):
        from modules.gaia_rust_bridge import connected_devices
        result = connected_devices()
        assert isinstance(result, list)

    def test_intrusions_returns_dict(self):
        from modules.gaia_rust_bridge import intrusions
        result = intrusions()
        assert isinstance(result, dict)
        assert "ok" in result


class TestRustBridgeJSONParsing:
    """Tests de parsing JSON des réponses FFI."""

    def test_call_ffi_parses_valid_json(self):
        from modules.gaia_ffi import _call_ffi

        mock_fn = MagicMock(return_value=b'{"ok": true, "result": {"count": 3}}')
        result = _call_ffi(mock_fn)
        assert result["ok"] is True
        assert result["result"]["count"] == 3

    def test_call_ffi_handles_null_pointer(self):
        from modules.gaia_ffi import _call_ffi

        mock_fn = MagicMock(return_value=None)
        result = _call_ffi(mock_fn)
        assert result["ok"] is False
        assert "null pointer" in result["error"]

    def test_call_ffi_handles_invalid_json(self):
        from modules.gaia_ffi import _call_ffi

        mock_fn = MagicMock(return_value=b"not json at all")
        result = _call_ffi(mock_fn)
        assert result["ok"] is False
        assert "JSON parse error" in result["error"]

    def test_call_ffi_str_parses_valid_json(self):
        from modules.gaia_ffi import _call_ffi_str

        mock_fn = MagicMock(return_value=b'{"ok": true, "device": "test"}')
        result = _call_ffi_str(mock_fn, "AA:BB:CC:DD:EE:FF")
        assert result["ok"] is True
        assert result["device"] == "test"

    def test_call_ffi_two_str_parses_valid_json(self):
        from modules.gaia_ffi import _call_ffi_two_str

        mock_fn = MagicMock(return_value=b'{"ok": true, "connected": true}')
        result = _call_ffi_two_str(mock_fn, "SSID", "password")
        assert result["ok"] is True


class TestRustBridgeFallback:
    """Tests du fallback Python quand la DLL est absente."""

    def test_fallback_returns_dict_on_dll_absent(self):
        """Vérifie que le fallback retourne toujours un dict avec 'ok'."""
        with patch("modules.gaia_ffi._ensure_rust", return_value=None):
            from modules.gaia_ffi import wifi_scan
            result = wifi_scan()
            assert isinstance(result, dict)
            assert "ok" in result

    def test_fallback_error_format(self):
        """Vérifie que le fallback erreur a le bon format."""
        mock_net = MagicMock()
        mock_net.wifi_scan.side_effect = Exception("DLL absente")
        with patch("modules.gaia_ffi._ensure_rust", return_value=False):
            with patch.dict(sys.modules, {"modules.network_devices": mock_net}):
                from importlib import reload
                import modules.gaia_ffi as ffi
                reload(ffi)
                result = ffi.wifi_scan()
                assert result["ok"] is False
                assert "Fallback Python" in result["error"]


class TestRustBridgeAPIContract:
    """Tests du contrat API: {ok: True/False, ...}."""

    def test_all_functions_return_dict_with_ok(self):
        from modules.gaia_rust_bridge import (
            wifi_scan, wifi_status, wifi_disconnect,
            bt_scan, bt_status, bt_disconnect,
            usb_scan, intrusions
        )
        functions = [
            wifi_scan, wifi_status, wifi_disconnect,
            bt_scan, bt_status, bt_disconnect,
            usb_scan, intrusions
        ]
        for fn in functions:
            result = fn()
            assert isinstance(result, dict), f"{fn.__name__} doit retourner un dict"
            assert "ok" in result, f"{fn.__name__} doit avoir 'ok'"
            assert isinstance(result["ok"], bool), f"{fn.__name__} 'ok' doit être bool"


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
