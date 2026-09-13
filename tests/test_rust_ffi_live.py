"""Appels FFI réels contre les cdylib compilées (skip si absentes).

Ne tourne pas sous le cache GAIA_TEST_MODE du pont Python : charge ctypes
directement depuis rust/target/debug ou modules/.
"""
from __future__ import annotations

import ctypes
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _find_so(stem: str, required_symbol: str | None = None) -> Path | None:
    """Préfère rust/target (build frais) à modules/ (copie parfois périmée)."""
    name = f"lib{stem}.so" if sys.platform != "win32" else f"{stem}.dll"
    candidates = (
        ROOT / "rust" / "target" / "debug" / name,
        ROOT / "rust" / "target" / "release" / name,
        ROOT / "modules" / name,
    )
    for p in candidates:
        if not p.exists():
            continue
        if required_symbol is None:
            return p
        try:
            lib = ctypes.CDLL(str(p))
            getattr(lib, required_symbol)
            return p
        except (AttributeError, OSError):
            continue
    return None


def _decode_and_free(lib, raw, free_name: str) -> dict:
    assert raw, "pointeur null"
    text = ctypes.cast(raw, ctypes.c_char_p).value.decode("utf-8")
    getattr(lib, free_name)(raw)
    return json.loads(text)


def test_live_system_telemetry_ffi():
    so = _find_so("gaia_system")
    if so is None:
        pytest.skip("libgaia_system.so / gaia_system.dll absent")
    lib = ctypes.CDLL(str(so))
    lib.system_telemetry_ffi.restype = ctypes.c_void_p
    lib.system_free_string.argtypes = [ctypes.c_void_p]
    data = _decode_and_free(lib, lib.system_telemetry_ffi(), "system_free_string")
    assert data["ok"] is True
    assert "telemetry" in data
    assert data["telemetry"]["host_name"]
    assert data["telemetry"]["is_simulated"] is False


def test_live_create_dream_seed_ffi():
    so = _find_so("gaia_create")
    if so is None:
        pytest.skip("libgaia_create.so / gaia_create.dll absent")
    lib = ctypes.CDLL(str(so))
    lib.create_dream_seed_ffi.restype = ctypes.c_void_p
    lib.create_dream_seed_ffi.argtypes = [ctypes.c_char_p]
    lib.create_free_string.argtypes = [ctypes.c_void_p]
    data = _decode_and_free(
        lib, lib.create_dream_seed_ffi(b"cuivre"), "create_free_string"
    )
    assert data["ok"] is True
    assert data["dream"]["id"].startswith("reve-")


def test_live_network_telemetry_ffi():
    so = _find_so("gaia_network", required_symbol="network_telemetry_ffi")
    if so is None:
        pytest.skip("libgaia_network.so / gaia_network.dll absent (symbole network_telemetry_ffi)")
    lib = ctypes.CDLL(str(so))
    lib.network_telemetry_ffi.restype = ctypes.c_void_p
    lib.free_string.argtypes = [ctypes.c_void_p]
    data = _decode_and_free(lib, lib.network_telemetry_ffi(), "free_string")
    assert data["ok"] is True
    assert "telemetry" in data
    assert "interfaces_count" in data["telemetry"]
    assert "connectivity" in data["telemetry"]


def test_live_knowledge_search_path_ffi(tmp_path):
    so = _find_so("gaia_knowledge")
    if so is None:
        pytest.skip("libgaia_knowledge.so / gaia_knowledge.dll absent")
    (tmp_path / "note.md").write_text("Gaia copper console knowledge\n", encoding="utf-8")
    lib = ctypes.CDLL(str(so))
    lib.knowledge_search_path_ffi.restype = ctypes.c_void_p
    lib.knowledge_search_path_ffi.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    lib.knowledge_free_string.argtypes = [ctypes.c_void_p]
    data = _decode_and_free(
        lib,
        lib.knowledge_search_path_ffi(str(tmp_path).encode(), b"copper"),
        "knowledge_free_string",
    )
    assert data["ok"] is True
    assert data["hits"]
