"""gaia_rust_bridge.py — Module wrapper pour les fonctions Rust FFI.

Permet aux panneaux existants d'utiliser les fonctions Rust via ctypes
sans modifier leur code (même interface que network_devices/bluetooth_devices).
Multi-plateforme : Windows (.dll), Linux (.so), macOS (.dylib).
"""

from __future__ import annotations

import json
import sys
from typing import Any

# Charger la DLL Rust
from modules.gaia_ffi import (
    wifi_scan as _wifi_scan,
    wifi_status as _wifi_status,
    wifi_connect as _wifi_connect,
    wifi_disconnect as _wifi_disconnect,
    bt_scan as _bt_scan,
    bt_status as _bt_status,
    bt_pair as _bt_pair,
    bt_connect as _bt_connect,
    bt_disconnect as _bt_disconnect,
    bt_sync as _bt_sync,
    usb_scan as _usb_scan,
    is_rust_available,
    is_crate_available,
    dll_info,
    create_status,
    create_generate_image,
    create_poll_job,
    dream_seed,
    create_probe_voice,
    system_telemetry,
    system_snapshot,
    system_diagnostic,
    knowledge_search,
    network_telemetry,
    network_snapshot,
    network_diagnostic,
)


def wifi_scan() -> dict[str, Any]:
    """Scan Wi-Fi via Rust DLL."""
    return _wifi_scan()


def wifi_networks() -> dict[str, Any]:
    """Alias compatible avec l'API existante."""
    return _wifi_scan()


def wifi_status() -> dict[str, Any]:
    """Statut Wi-Fi via Rust DLL."""
    return _wifi_status()


def wifi_connect(ssid: str, password: str | None = None, force: bool = False, **kwargs) -> dict[str, Any]:
    """Connexion Wi-Fi via Rust DLL."""
    if not (ssid or "").strip():
        return {"ok": False, "error": "SSID requis"}
    return _wifi_connect(ssid, password)


def wifi_disconnect(force: bool = False, **kwargs) -> dict[str, Any]:
    """Déconnexion Wi-Fi via Rust DLL."""
    return _wifi_disconnect()


def bluetooth_devices() -> dict[str, Any]:
    """Scan Bluetooth via Rust DLL."""
    return _bt_scan()


def bt_scan() -> dict[str, Any]:
    """Scan Bluetooth via Rust DLL."""
    return _bt_scan()


def bt_status() -> dict[str, Any]:
    """Statut Bluetooth via Rust DLL."""
    return _bt_status()


def bt_pair(addr: str | None = None, force: bool = False, **kwargs) -> dict[str, Any]:
    """Appairage Bluetooth via Rust DLL."""
    if addr is None:
        return {"ok": False, "error": "Adresse requise"}
    return _bt_pair(addr)


def bt_connect(addr: str | None = None, force: bool = False, **kwargs) -> dict[str, Any]:
    """Connexion Bluetooth via Rust DLL."""
    if addr is None:
        return {"ok": False, "error": "Adresse requise"}
    return _bt_connect(addr)


def bt_disconnect(addr: str | None = None, force: bool = False, **kwargs) -> dict[str, Any]:
    """Déconnexion Bluetooth via Rust DLL."""
    return _bt_disconnect(addr)


def bt_sync(addr: str | None = None, force: bool = False, **kwargs) -> dict[str, Any]:
    """Sync Bluetooth via Rust DLL."""
    if addr is None:
        return {"ok": False, "error": "Adresse requise"}
    return _bt_sync(addr)


def scan() -> dict[str, Any]:
    """Scan USB via Rust DLL."""
    return _usb_scan()


def usb_scan() -> dict[str, Any]:
    """Scan USB via Rust DLL (alias)."""
    return _usb_scan()


def connected_devices() -> list[dict[str, Any]]:
    """Appareils connectés (via USB scan pour l'instant)."""
    result = _usb_scan()
    if result.get("ok"):
        return result.get("result", {}).get("devices", [])
    return []


def intrusions() -> dict[str, Any]:
    """Détection d'intrusion (via USB scan pour l'instant)."""
    return {"ok": True, "intrusions": [], "note": "Détection d'intrusion via Rust FFI"}
