"""Tests du pont FFI create / system / knowledge (fallback + contrat API).

Sous GAIA_TEST_MODE=1 aucun .so/.dll n'est chargé — on valide le fallback.
Les appels live cdylib sont dans test_rust_ffi_live.py.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class TestCreateFallback:
    def test_create_status_returns_ok_contract(self):
        from modules.gaia_ffi import create_status

        res = create_status()
        assert isinstance(res, dict)
        assert "ok" in res
        assert res.get("backend") in ("python", "rust")

    def test_dream_seed_empty_prompt_is_error(self):
        from modules.gaia_ffi import dream_seed

        res = dream_seed("   ")
        assert res.get("ok") is False
        assert "Prompt" in res.get("error", "")

    def test_dream_seed_same_prompt_same_id(self):
        from modules.gaia_ffi import dream_seed

        a = dream_seed("cuivre")
        b = dream_seed("cuivre")
        assert a.get("ok") is True
        assert a.get("dream", {}).get("id") == b.get("dream", {}).get("id")

    def test_create_generate_rejects_empty_prompt(self):
        from modules.gaia_ffi import create_generate_image

        res = create_generate_image("  ")
        assert res.get("ok") is False

    def test_create_probe_voice_contract(self):
        from modules.gaia_ffi import create_probe_voice

        res = create_probe_voice()
        assert res.get("ok") is True
        assert "tts_available" in res


class TestSystemFallback:
    def test_system_telemetry_dict_ok(self):
        from modules.gaia_ffi import system_telemetry

        res = system_telemetry()
        assert isinstance(res, dict)
        assert "ok" in res
        assert res.get("backend") in ("python", "rust")

    def test_system_diagnostic_dict(self):
        from modules.gaia_ffi import system_diagnostic

        res = system_diagnostic()
        assert isinstance(res, dict)
        assert "ok" in res


class TestNetworkServiceFallback:
    """Télémétrie / diagnostic réseau — fallback Python sous GAIA_TEST_MODE."""

    def test_network_telemetry_ok_contract(self):
        from modules.gaia_ffi import network_telemetry

        res = network_telemetry()
        assert isinstance(res, dict)
        assert res.get("ok") is True
        assert res.get("backend") == "python"
        tel = res.get("telemetry")
        assert isinstance(tel, dict)
        assert "interfaces_count" in tel
        assert "connectivity" in tel
        assert tel.get("source") == "python-fallback"
        assert tel.get("is_simulated") is True

    def test_network_snapshot_ok_contract(self):
        from modules.gaia_ffi import network_snapshot

        res = network_snapshot()
        assert res.get("ok") is True
        assert res.get("backend") == "python"
        assert isinstance(res.get("snapshot"), dict)

    def test_network_diagnostic_ok_contract(self):
        from modules.gaia_ffi import network_diagnostic

        res = network_diagnostic()
        assert res.get("ok") is True
        assert res.get("backend") == "python"
        diag = res.get("diagnostic")
        assert isinstance(diag, dict)
        assert diag.get("status") in ("normal", "degraded", "critical")

    def test_create_poll_job_empty_id_is_error(self):
        from modules.gaia_ffi import create_poll_job

        res = create_poll_job("  ")
        assert res.get("ok") is False
        assert "job_id" in res.get("error", "").lower()


class TestKnowledgeFallback:
    def test_empty_query_rejected(self):
        from modules.gaia_ffi import knowledge_search

        res = knowledge_search("  ")
        assert res.get("ok") is False
        assert res.get("hits") == []

    def test_search_returns_dict(self):
        from modules.gaia_ffi import knowledge_search

        res = knowledge_search("gaia")
        assert isinstance(res, dict)
        assert "ok" in res


class TestBridgeExports:
    def test_rust_bridge_reexports_new_api(self):
        from modules.gaia_rust_bridge import (
            create_poll_job,
            create_status,
            dream_seed,
            is_crate_available,
            knowledge_search,
            network_diagnostic,
            network_telemetry,
            system_telemetry,
        )

        assert callable(create_status)
        assert callable(create_poll_job)
        assert callable(dream_seed)
        assert callable(system_telemetry)
        assert callable(network_telemetry)
        assert callable(network_diagnostic)
        assert callable(knowledge_search)
        assert is_crate_available("create") is False
        assert is_crate_available("system") is False
        assert is_crate_available("network") is False

    def test_dll_info_lists_crates(self):
        from modules.gaia_ffi import dll_info, native_lib_name

        info = dll_info()
        assert "libs" in info
        for crate in ("network", "create", "system", "knowledge"):
            assert crate in info["libs"]
            assert info["libs"][crate]["available"] is False
        assert native_lib_name("win32", crate="create") == "gaia_create.dll"
        assert native_lib_name("linux", crate="system") == "libgaia_system.so"


class TestNativeLibNameCompat:
    def test_default_still_network(self):
        from modules.gaia_ffi import native_lib_name

        assert native_lib_name("win32") == "gaia_network.dll"
        assert native_lib_name("linux") == "libgaia_network.so"
