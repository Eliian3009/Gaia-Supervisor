"""gaia_ffi.py — Bridge Python ctypes → bibliothèques natives Rust pour Gaia-Opal.

Charge les cdylib :
  - gaia_network  — Wi-Fi, Bluetooth, USB
  - gaia_create   — ComfyUI / rêves / voix locale
  - gaia_system   — télémétrie / snapshot / diagnostic
  - gaia_knowledge — index + recherche ponctuelle d'un dossier

Fallback vers les modules Python existants si la bibliothèque est absente.
Sous `GAIA_TEST_MODE=1` aucun binaire natif n'est chargé.
macOS : noms prévus, binaires **non versionnés** dans ce dépôt.
"""

import ctypes
import json
import os
import sys
from pathlib import Path
from typing import Any

_CRATE_STEMS = {
    "network": "gaia_network",
    "create": "gaia_create",
    "system": "gaia_system",
    "knowledge": "gaia_knowledge",
}

# ── Chargement DLL ──────────────────────────────────────────────────────────
_dll: ctypes.CDLL | None = None
_dll_path: Path | None = None
_libs: dict[str, ctypes.CDLL] = {}
_lib_paths: dict[str, Path] = {}

def native_lib_name(platform: str | None = None, crate: str = "network") -> str:
    """Nom du fichier natif selon l'OS (Windows .dll / Linux .so).

    `crate` : network (défaut, contrat historique), create, system, knowledge.
    """
    plat = sys.platform if platform is None else platform
    stem = _CRATE_STEMS.get(crate, "gaia_network")
    if plat == "win32":
        return f"{stem}.dll"
    if plat == "darwin":
        return f"lib{stem}.dylib"
    return f"lib{stem}.so"


def _lib_candidates(lib_name: str) -> list[Path]:
    root = Path(__file__).resolve().parent.parent
    return [
        Path(__file__).parent / lib_name,
        root / "modules" / lib_name,
        root / "rust" / "target" / "release" / lib_name,
        root / "rust" / "target" / "debug" / lib_name,
        root / "target" / "release" / lib_name,
        Path.cwd() / lib_name,
    ]


def _find_dll() -> Path | None:
    """Cherche la bibliothèque gaia_network dans plusieurs emplacements."""
    return _find_lib("network")


def _find_lib(crate: str) -> Path | None:
    """Cherche une cdylib Rust. None si tests ou fichier absent."""
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return None
    lib_name = native_lib_name(crate=crate)
    for p in _lib_candidates(lib_name):
        if p.exists():
            return p
    return None

def _load_dll() -> ctypes.CDLL | None:
    return _load_crate("network")

def _bind_c_string(lib: ctypes.CDLL, name: str, argtypes: list) -> None:
    fn = getattr(lib, name)
    fn.restype = ctypes.c_void_p
    fn.argtypes = argtypes


def _setup_dll_types(lib: ctypes.CDLL) -> None:
    """Configure les types de retour et arguments (gaia-network)."""
    lib.free_string.restype = None
    lib.free_string.argtypes = [ctypes.c_void_p]

    _bind_c_string(lib, "wifi_scan_ffi", [])
    _bind_c_string(lib, "wifi_status_ffi", [])
    _bind_c_string(lib, "wifi_connect_ffi", [ctypes.c_char_p, ctypes.c_char_p])
    _bind_c_string(lib, "wifi_disconnect_ffi", [])

    _bind_c_string(lib, "bt_scan_ffi", [])
    _bind_c_string(lib, "bt_status_ffi", [])
    _bind_c_string(lib, "bt_pair_ffi", [ctypes.c_char_p])
    _bind_c_string(lib, "bt_connect_ffi", [ctypes.c_char_p])
    _bind_c_string(lib, "bt_disconnect_ffi", [ctypes.c_char_p])
    _bind_c_string(lib, "bt_sync_ffi", [ctypes.c_char_p])

    _bind_c_string(lib, "usb_scan_ffi", [])
    _bind_c_string(lib, "network_telemetry_ffi", [])
    _bind_c_string(lib, "network_snapshot_ffi", [])
    _bind_c_string(lib, "network_diagnostic_ffi", [])


def _setup_create_types(lib: ctypes.CDLL) -> None:
    lib.create_free_string.restype = None
    lib.create_free_string.argtypes = [ctypes.c_void_p]
    _bind_c_string(lib, "create_probe_comfyui_ffi", [ctypes.c_char_p])
    _bind_c_string(
        lib,
        "create_generate_image_ffi",
        [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint],
    )
    _bind_c_string(lib, "create_poll_job_ffi", [ctypes.c_char_p, ctypes.c_char_p])
    _bind_c_string(lib, "create_dream_seed_ffi", [ctypes.c_char_p])
    _bind_c_string(lib, "create_probe_voice_ffi", [ctypes.c_char_p, ctypes.c_char_p])


def _setup_system_types(lib: ctypes.CDLL) -> None:
    lib.system_free_string.restype = None
    lib.system_free_string.argtypes = [ctypes.c_void_p]
    _bind_c_string(lib, "system_telemetry_ffi", [])
    _bind_c_string(lib, "system_snapshot_ffi", [])
    _bind_c_string(lib, "system_diagnostic_ffi", [])


def _setup_knowledge_types(lib: ctypes.CDLL) -> None:
    lib.knowledge_free_string.restype = None
    lib.knowledge_free_string.argtypes = [ctypes.c_void_p]
    _bind_c_string(lib, "knowledge_search_path_ffi", [ctypes.c_char_p, ctypes.c_char_p])


_SETUP = {
    "network": _setup_dll_types,
    "create": _setup_create_types,
    "system": _setup_system_types,
    "knowledge": _setup_knowledge_types,
}

_FREE_NAME = {
    "network": "free_string",
    "create": "create_free_string",
    "system": "system_free_string",
    "knowledge": "knowledge_free_string",
}


def _load_crate(crate: str) -> ctypes.CDLL | None:
    if crate in _libs:
        return _libs[crate]
    path = _find_lib(crate)
    if path is None:
        return None
    try:
        lib = ctypes.CDLL(str(path))
        _SETUP[crate](lib)
        _libs[crate] = lib
        _lib_paths[crate] = path
        if crate == "network":
            global _dll, _dll_path
            _dll = lib
            _dll_path = path
        return lib
    except Exception as e:
        print(f"[gaia_ffi] load {crate} failed: {e}")
        return None


def _decode_raw(raw: Any, free_fn: Any | None = None) -> str | None:
    if raw is None:
        return None
    if isinstance(raw, bytes):
        return raw.decode("utf-8")
    if isinstance(raw, str):
        return raw
    text_b = ctypes.cast(raw, ctypes.c_char_p).value
    if free_fn is not None:
        try:
            free_fn(raw)
        except Exception:
            pass
    if text_b is None:
        return None
    return text_b.decode("utf-8")


def _parse_json(raw: Any, free_fn: Any | None = None) -> dict[str, Any]:
    if raw is None:
        return {"ok": False, "error": "null pointer from Rust"}
    try:
        text = _decode_raw(raw, free_fn)
        if text is None:
            return {"ok": False, "error": "null pointer from Rust"}
        return json.loads(text)
    except Exception as e:
        return {"ok": False, "error": f"JSON parse error: {e}"}


def _call_crate(crate: str, fn_name: str, *args: Any) -> dict[str, Any]:
    lib = _load_crate(crate)
    if lib is None:
        return {"ok": False, "error": f"bibliothèque {crate} absente"}
    fn = getattr(lib, fn_name)
    raw = fn(*args)
    free_fn = getattr(lib, _FREE_NAME[crate], None)
    return _parse_json(raw, free_fn)

def _call_ffi(fn) -> dict[str, Any]:
    """Appelle une fonction FFI et parse le JSON retourné."""
    raw = fn()
    return _parse_json(raw, getattr(_dll, "free_string", None) if _dll is not None else None)

def _call_ffi_str(fn, s: str | None) -> dict[str, Any]:
    """Appelle une fonction FFI avec argument string."""
    raw = fn(None if s is None else s.encode("utf-8"))
    return _parse_json(raw, getattr(_dll, "free_string", None) if _dll is not None else None)

def _call_ffi_two_str(fn, s1: str, s2: str | None) -> dict[str, Any]:
    """Appelle une fonction FFI avec deux arguments string."""
    b1 = s1.encode("utf-8") if s1 else None
    b2 = s2.encode("utf-8") if s2 else None
    raw = fn(b1, b2)
    return _parse_json(raw, getattr(_dll, "free_string", None) if _dll is not None else None)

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


def _python_network_fallback() -> dict[str, Any]:
    """Télémétrie réseau minimale (Trust=0, lecture seule) si la DLL manque."""
    wifi: dict[str, Any] = {}
    bt: dict[str, Any] = {}
    try:
        from modules.network_devices import wifi_status as _w

        wifi = _w() or {}
    except Exception:
        wifi = {}
    try:
        from modules.bluetooth_devices import bt_status as _b

        bt = _b() or {}
    except Exception:
        bt = {}
    connected = bool(wifi.get("connected"))
    connectivity = "online" if connected else "unknown"
    wifi_state = "available" if connected or wifi.get("ok") else "unavailable"
    bt_ok = bool(bt.get("ok") or bt.get("powered") or bt.get("paired_count"))
    return {
        "interfaces_count": 1 if connected else 0,
        "active_interfaces_count": 1 if connected else 0,
        "primary_ip": None,
        "connectivity": connectivity,
        "wifi_state": wifi_state,
        "bluetooth_state": "available" if bt_ok else "unavailable",
        "total_rx_bytes": 0,
        "total_tx_bytes": 0,
        "is_simulated": True,
        "source": "python-fallback",
        "wifi": wifi,
        "bluetooth": bt,
    }


def network_telemetry() -> dict[str, Any]:
    """Télémétrie réseau via Rust. Fallback Python si DLL absente."""
    if _ensure_rust() and _dll is not None and hasattr(_dll, "network_telemetry_ffi"):
        res = _call_ffi(_dll.network_telemetry_ffi)
        res["backend"] = "rust"
        return res
    try:
        tel = _python_network_fallback()
        return {"ok": True, "telemetry": tel, "backend": "python"}
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}", "backend": "python"}


def network_snapshot() -> dict[str, Any]:
    """Snapshot réseau via Rust. Fallback : même forme que la télémétrie Python."""
    if _ensure_rust() and _dll is not None and hasattr(_dll, "network_snapshot_ffi"):
        res = _call_ffi(_dll.network_snapshot_ffi)
        res["backend"] = "rust"
        return res
    tel = _python_network_fallback()
    return {
        "ok": True,
        "backend": "python",
        "snapshot": {
            "source": tel["source"],
            "is_simulated": True,
            "interfaces": [],
            "connectivity": {"status": tel["connectivity"]},
            "wifi": {"state": tel["wifi_state"]},
            "bluetooth": {"state": tel["bluetooth_state"]},
        },
    }


def network_diagnostic() -> dict[str, Any]:
    """Diagnostic santé réseau via Rust. Fallback lecture seule Python."""
    if _ensure_rust() and _dll is not None and hasattr(_dll, "network_diagnostic_ffi"):
        res = _call_ffi(_dll.network_diagnostic_ffi)
        res["backend"] = "rust"
        return res
    tel = _python_network_fallback()
    status = "normal" if tel["connectivity"] == "online" else "degraded"
    return {
        "ok": True,
        "backend": "python",
        "diagnostic": {
            "status": status,
            "source": tel["source"],
            "issues": []
            if status == "normal"
            else [
                {
                    "subsystem": "connectivity",
                    "severity": status,
                    "message": "Connectivité non confirmée (fallback Python)",
                }
            ],
            "remediation_guidance": [],
        },
    }

# ── Info ───────────────────────────────────────────────────────────────────

def is_rust_available() -> bool:
    """Retourne True si la bibliothèque native Rust est chargée."""
    return _ensure_rust()

def dll_info() -> dict[str, Any]:
    """Informations sur le bridge FFI (clés historiques `dll_*` conservées)."""
    dll = _load_dll()
    libs = {}
    for crate in _CRATE_STEMS:
        loaded = _load_crate(crate)
        libs[crate] = {
            "available": loaded is not None,
            "path": str(_lib_paths[crate]) if crate in _lib_paths else None,
            "lib_name": native_lib_name(crate=crate),
        }
    return {
        "rust_available": dll is not None,
        "dll_path": str(_dll_path) if _dll_path else None,
        "python_fallback": dll is None,
        "lib_name": native_lib_name(),
        "libs": libs,
    }


def is_crate_available(crate: str) -> bool:
    """True si la cdylib du crate est chargée."""
    return _load_crate(crate) is not None


# ── Create (ComfyUI / rêves / voix) ─────────────────────────────────────────

_DEFAULT_COMFY = "http://127.0.0.1:8188"


def create_status(endpoint: str | None = None) -> dict[str, Any]:
    """Statut ComfyUI via Rust. Fallback Python (comfyui_client) si DLL absente."""
    ep = (endpoint or _DEFAULT_COMFY).rstrip("/")
    if is_crate_available("create"):
        res = _call_crate("create", "create_probe_comfyui_ffi", ep.encode("utf-8"))
        res["backend"] = "rust"
        return res
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {
            "ok": True,
            "available": False,
            "endpoint": ep,
            "kind": "comfy_ui",
            "detail": "NON DISPONIBLE : GAIA_TEST_MODE",
            "backend": "python",
        }
    try:
        from modules.comfyui_client import comfyui_client

        online = bool(comfyui_client.is_online())
        return {
            "ok": True,
            "available": online,
            "endpoint": ep,
            "kind": "comfy_ui",
            "detail": None if online else "NON DISPONIBLE : fallback Python",
            "backend": "python",
        }
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}", "backend": "python"}


def create_generate_image(
    prompt: str,
    endpoint: str | None = None,
    width: int = 512,
    height: int = 512,
    steps: int = 8,
) -> dict[str, Any]:
    """Soumet un prompt ComfyUI via Rust. Fallback : statut Python seulement."""
    if not (prompt or "").strip():
        return {"ok": False, "error": "Prompt vide"}
    ep = (endpoint or _DEFAULT_COMFY).rstrip("/")
    if is_crate_available("create"):
        res = _call_crate(
            "create",
            "create_generate_image_ffi",
            ep.encode("utf-8"),
            prompt.encode("utf-8"),
            ctypes.c_uint(width),
            ctypes.c_uint(height),
            ctypes.c_uint(steps),
        )
        res["backend"] = "rust"
        return res
    status = create_status(ep)
    if not status.get("available"):
        return {
            "ok": False,
            "error": status.get("detail") or "ComfyUI NON DISPONIBLE",
            "backend": "python",
        }
    try:
        from modules.comfyui_client import comfyui_client

        path = comfyui_client.generate_image(prompt, width=width, height=height, steps=steps)
        if path:
            return {"ok": True, "img": path, "backend": "python"}
        return {"ok": False, "error": "ComfyUI n'a pas renvoyé d'image", "backend": "python"}
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}", "backend": "python"}


def dream_seed(prompt: str) -> dict[str, Any]:
    """Graine de rêve locale via Rust. Fallback déterministe Python."""
    if is_crate_available("create"):
        res = _call_crate("create", "create_dream_seed_ffi", (prompt or "").encode("utf-8"))
        res["backend"] = "rust"
        return res
    if not (prompt or "").strip():
        return {"ok": False, "error": "Prompt vide", "backend": "python"}
    acc = 7
    for b in prompt.encode("utf-8"):
        acc = (acc * 31 + b) & 0xFFFFFFFFFFFFFFFF
    motifs = ("cuivre patiné", "brume lente", "racines de bronze", "aube terreuse")
    m1 = motifs[acc % len(motifs)]
    m2 = motifs[(acc // 13) % len(motifs)]
    return {
        "ok": True,
        "backend": "python",
        "dream": {
            "id": f"reve-{acc:016x}",
            "seed_prompt": f"{prompt}, {m1}, {m2}",
            "status": "reve",
        },
    }


def create_poll_job(job_id: str, endpoint: str | None = None) -> dict[str, Any]:
    """Interroge l'historique ComfyUI via Rust. Fallback : refuse sans DLL."""
    jid = (job_id or "").strip()
    if not jid:
        return {"ok": False, "error": "job_id vide", "backend": "python"}
    ep = (endpoint or _DEFAULT_COMFY).rstrip("/")
    if is_crate_available("create"):
        res = _call_crate(
            "create",
            "create_poll_job_ffi",
            ep.encode("utf-8"),
            jid.encode("utf-8"),
        )
        res["backend"] = "rust"
        return res
    return {
        "ok": False,
        "error": "bibliothèque create absente — polling ComfyUI indisponible",
        "backend": "python",
    }


def create_probe_voice(
    tts_endpoint: str = "http://127.0.0.1:5000",
    stt_endpoint: str = "http://127.0.0.1:8080",
) -> dict[str, Any]:
    if is_crate_available("create"):
        res = _call_crate(
            "create",
            "create_probe_voice_ffi",
            tts_endpoint.encode("utf-8"),
            stt_endpoint.encode("utf-8"),
        )
        res["backend"] = "rust"
        return res
    return {
        "ok": True,
        "tts_available": False,
        "stt_available": False,
        "detail": "NON DISPONIBLE : aucun serveur vocal local détecté",
        "backend": "python",
    }


# ── System (télémétrie) ─────────────────────────────────────────────────────

def system_telemetry() -> dict[str, Any]:
    """Télémétrie CPU/RAM via Rust. Fallback : observabilité Python."""
    if is_crate_available("system"):
        res = _call_crate("system", "system_telemetry_ffi")
        res["backend"] = "rust"
        return res
    try:
        from core import observability as obs

        snap = obs.snapshot(include_peer=False)
        return {"ok": True, "telemetry": snap, "backend": "python"}
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}", "backend": "python"}


def system_snapshot() -> dict[str, Any]:
    if is_crate_available("system"):
        res = _call_crate("system", "system_snapshot_ffi")
        res["backend"] = "rust"
        return res
    return system_telemetry()


def system_diagnostic() -> dict[str, Any]:
    if is_crate_available("system"):
        res = _call_crate("system", "system_diagnostic_ffi")
        res["backend"] = "rust"
        return res
    try:
        from core import observability as obs

        snap = obs.snapshot(include_peer=False)
        return {"ok": True, "diagnostic": snap, "backend": "python"}
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}", "backend": "python"}


# ── Knowledge (recherche dossier) ───────────────────────────────────────────

def knowledge_search(query: str, root: str | None = None) -> dict[str, Any]:
    """Indexe + cherche un dossier via Rust. Fallback : search_all Python."""
    q = (query or "").strip()
    if not q:
        return {"ok": False, "error": "requête vide", "hits": []}
    if is_crate_available("knowledge") and root:
        res = _call_crate(
            "knowledge",
            "knowledge_search_path_ffi",
            root.encode("utf-8"),
            q.encode("utf-8"),
        )
        res["backend"] = "rust"
        return res
    try:
        from core.knowledge import search_all

        res = search_all(q)
        res["backend"] = "python"
        return res
    except Exception as e:
        return {"ok": False, "error": f"Fallback Python: {e}", "backend": "python", "hits": []}

# ── Test rapide ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Gaia FFI Bridge Test ===")
    print(f"DLL info: {dll_info()}")
    print(f"Wi-Fi scan: {wifi_scan()}")
    print(f"BT scan: {bt_scan()}")
    print(f"USB scan: {usb_scan()}")
