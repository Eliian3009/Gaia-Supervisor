"""gaia_ffi.py — Bridge Python ctypes → bibliothèque native Rust pour Gaia-Opal.

Charge `gaia_network.dll` (Windows), `libgaia_network.so` (Linux / Omarchy)
ou `libgaia_network.dylib` (macOS) et expose Wi-Fi, Bluetooth, USB.
Fallback vers les modules Python existants si la bibliothèque est absente.
macOS : nom prévu, binaire **non versionné** dans ce dépôt.
"""

import ctypes
import json
import os
import sys
from pathlib import Path
from typing import Any

# ── Chargement DLL ──────────────────────────────────────────────────────────
_dll: ctypes.CDLL | None = None
_dll_path: Path | None = None

def native_lib_name(platform: str | None = None) -> str:
    """Nom du fichier natif gaia_network selon l'OS (Windows .dll / Linux .so)."""
    plat = sys.platform if platform is None else platform
    if plat == "win32":
        return "gaia_network.dll"
    if plat == "darwin":
        return "libgaia_network.dylib"
    return "libgaia_network.so"


def _find_dll() -> Path | None:
    """Cherche la bibliothèque gaia_network dans plusieurs emplacements."""
    # TRUST=0 / tests : ne jamais charger de binaire natif (segfaults FFI).
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return None
    lib_name = native_lib_name()

    candidates = [
        Path(__file__).parent / lib_name,
        Path(__file__).parent.parent / "modules" / lib_name,
        Path(__file__).parent.parent / "target" / "release" / lib_name,
        Path.cwd() / lib_name,
    ]
    for p in candidates:
        if p.exists():
            return p
    return None

def _load_dll() -> ctypes.CDLL | None:
    global _dll, _dll_path
    if _dll is not None:
        return _dll
    
    _dll_path = _find_dll()
    if _dll_path is None:
        return None
    
    try:
        _dll = ctypes.CDLL(str(_dll_path))
        _setup_dll_types(_dll)
        return _dll
    except Exception as e:
        print(f"[gaia_ffi] DLL load failed: {e}")
        return None

def _setup_dll_types(lib: ctypes.CDLL) -> None:
    """Configure les types de retour et arguments."""
    # free_string
    lib.free_string.restype = None
    lib.free_string.argtypes = [ctypes.c_char_p]
    
    # Wi-Fi
    lib.wifi_scan_ffi.restype = ctypes.c_char_p
    lib.wifi_scan_ffi.argtypes = []
    lib.wifi_status_ffi.restype = ctypes.c_char_p
    lib.wifi_status_ffi.argtypes = []
    lib.wifi_connect_ffi.restype = ctypes.c_char_p
    lib.wifi_connect_ffi.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.wifi_disconnect_ffi.restype = ctypes.c_char_p
    lib.wifi_disconnect_ffi.argtypes = []
    
    # Bluetooth
    lib.bt_scan_ffi.restype = ctypes.c_char_p
    lib.bt_scan_ffi.argtypes = []
    lib.bt_status_ffi.restype = ctypes.c_char_p
    lib.bt_status_ffi.argtypes = []
    lib.bt_pair_ffi.restype = ctypes.c_char_p
    lib.bt_pair_ffi.argtypes = [ctypes.c_char_p]
    lib.bt_connect_ffi.restype = ctypes.c_char_p
    lib.bt_connect_ffi.argtypes = [ctypes.c_char_p]
    lib.bt_disconnect_ffi.restype = ctypes.c_char_p
    lib.bt_disconnect_ffi.argtypes = [ctypes.c_char_p]
    lib.bt_sync_ffi.restype = ctypes.c_char_p
    lib.bt_sync_ffi.argtypes = [ctypes.c_char_p]
    
    # USB
    lib.usb_scan_ffi.restype = ctypes.c_char_p
    lib.usb_scan_ffi.argtypes = []

def _call_ffi(fn) -> dict[str, Any]:
    """Appelle une fonction FFI et parse le JSON retourné."""
    raw = fn()
    if raw is None:
        return {"ok": False, "error": "null pointer from Rust"}
    try:
        text = raw.decode("utf-8") if isinstance(raw, bytes) else str(raw)
        return json.loads(text)
    except Exception as e:
        return {"ok": False, "error": f"JSON parse error: {e}"}

def _call_ffi_str(fn, s: str | None) -> dict[str, Any]:
    """Appelle une fonction FFI avec argument string."""
    if s is None:
        raw = fn(None)
    else:
        raw = fn(s.encode("utf-8"))
    if raw is None:
        return {"ok": False, "error": "null pointer from Rust"}
    try:
        text = raw.decode("utf-8") if isinstance(raw, bytes) else str(raw)
        return json.loads(text)
    except Exception as e:
        return {"ok": False, "error": f"JSON parse error: {e}"}

def _call_ffi_two_str(fn, s1: str, s2: str | None) -> dict[str, Any]:
    """Appelle une fonction FFI avec deux arguments string."""
    b1 = s1.encode("utf-8") if s1 else None
    b2 = s2.encode("utf-8") if s2 else None
    raw = fn(b1, b2)
    if raw is None:
        return {"ok": False, "error": "null pointer from Rust"}
    try:
        text = raw.decode("utf-8") if isinstance(raw, bytes) else str(raw)
        return json.loads(text)
    except Exception as e:
        return {"ok": False, "error": f"JSON parse error: {e}"}

def _ensure_rust() -> bool:
    """Vérifie que la DLL Rust est chargée."""
    return _load_dll() is not None

# ── API Publique ────────────────────────────────────────────────────────────

def wifi_scan() -> dict[str, Any]:
    """Scan Wi-Fi via Rust DLL. Fallback Python si DLL absente."""
    if _ensure_rust():
        return _call_ffi(_dll.wifi_scan_ffi)
    # Fallback Python
    try:
        from modules.network_devices import wifi_scan as _w
        return _w()
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def wifi_status() -> dict[str, Any]:
    """Statut Wi-Fi via Rust DLL."""
    if _ensure_rust():
        return _call_ffi(_dll.wifi_status_ffi)
    try:
        from modules.network_devices import wifi_status as _w
        return _w()
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def wifi_connect(ssid: str, password: str | None = None) -> dict[str, Any]:
    """Connexion Wi-Fi via Rust DLL."""
    if not (ssid or "").strip():
        return {"ok": False, "error": "SSID requis"}
    if _ensure_rust():
        return _call_ffi_two_str(_dll.wifi_connect_ffi, ssid, password)
    try:
        from modules.network_devices import wifi_connect as _w
        return _w(ssid, password=password)
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def wifi_disconnect() -> dict[str, Any]:
    """Déconnexion Wi-Fi via Rust DLL."""
    if _ensure_rust():
        return _call_ffi(_dll.wifi_disconnect_ffi)
    try:
        from modules.network_devices import wifi_disconnect as _w
        return _w()
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def bt_scan() -> dict[str, Any]:
    """Scan Bluetooth via Rust DLL."""
    if _ensure_rust():
        return _call_ffi(_dll.bt_scan_ffi)
    try:
        from modules.bluetooth_devices import bt_scan as _b
        return _b()
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def bt_status() -> dict[str, Any]:
    """Statut Bluetooth via Rust DLL."""
    if _ensure_rust():
        return _call_ffi(_dll.bt_status_ffi)
    try:
        from modules.bluetooth_devices import bt_status as _b
        return _b()
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def bt_pair(addr: str) -> dict[str, Any]:
    """Appairage Bluetooth via Rust DLL."""
    if _ensure_rust():
        return _call_ffi_str(_dll.bt_pair_ffi, addr)
    try:
        from modules.bluetooth_devices import bt_pair as _b
        return _b(addr)
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def bt_connect(addr: str) -> dict[str, Any]:
    """Connexion Bluetooth via Rust DLL."""
    if _ensure_rust():
        return _call_ffi_str(_dll.bt_connect_ffi, addr)
    try:
        from modules.bluetooth_devices import bt_connect as _b
        return _b(addr)
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def bt_disconnect(addr: str | None = None) -> dict[str, Any]:
    """Déconnexion Bluetooth via Rust DLL."""
    if _ensure_rust():
        return _call_ffi_str(_dll.bt_disconnect_ffi, addr)
    try:
        from modules.bluetooth_devices import bt_disconnect as _b
        return _b(addr)
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def bt_sync(addr: str) -> dict[str, Any]:
    """Sync Bluetooth via Rust DLL."""
    if _ensure_rust():
        return _call_ffi_str(_dll.bt_sync_ffi, addr)
    try:
        from modules.bluetooth_devices import bt_sync as _b
        return _b(addr)
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

def usb_scan() -> dict[str, Any]:
    """Scan USB via Rust DLL."""
    if _ensure_rust():
        return _call_ffi(_dll.usb_scan_ffi)
    try:
        from modules.usb_watch import scan as _u
        return _u()
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}"}

# ── Info ───────────────────────────────────────────────────────────────────

def is_rust_available() -> bool:
    """Retourne True si la bibliothèque native Rust est chargée."""
    return _ensure_rust()

def dll_info() -> dict[str, Any]:
    """Informations sur le bridge FFI (clés historiques `dll_*` conservées)."""
    dll = _load_dll()
    return {
        "rust_available": dll is not None,
        "dll_path": str(_dll_path) if _dll_path else None,
        "python_fallback": dll is None,
        "lib_name": native_lib_name(),
    }

# ── Test rapide ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Gaia FFI Bridge Test ===")
    print(f"DLL info: {dll_info()}")
    print(f"Wi-Fi scan: {wifi_scan()}")
    print(f"BT scan: {bt_scan()}")
    print(f"USB scan: {usb_scan()}")
