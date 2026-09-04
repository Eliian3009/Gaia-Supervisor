"""Contrats des profils de déploiement Gaia (PC, mini-PC, clients, Omarchy)."""
from __future__ import annotations

import os


def test_resolve_profile_auto_prefers_explicit_environment(monkeypatch):
    from core.device_profiles import resolve_profile

    monkeypatch.setenv("GAIA_DEVICE_PROFILE", "tablet")
    assert resolve_profile("auto") == "tablet"


def test_profile_overrides_preserve_two_node_topology():
    from core.device_profiles import profile_overrides

    windows = profile_overrides("windows")
    minipc = profile_overrides("minipc")
    tablet = profile_overrides("tablet")

    assert windows["self_name"] == "pc-puissance"
    assert windows["self_role"] == "compute"
    assert minipc["self_name"] == "mini-pc"
    assert minipc["self_role"] == "head"
    assert tablet["node_kind"] == "client"
    assert tablet["register_as_node"] is False


def test_node_registry_is_canonical_for_every_device_profile(monkeypatch):
    import core.gaia_common as gc
    import kernel.node as node
    from core.device_profiles import PROFILES, profile_overrides

    original = dict(getattr(gc, "_runtime_override", {}))
    try:
        for profile in PROFILES:
            gc._runtime_override.clear()
            gc.update_runtime_config(profile_overrides(profile))
            monkeypatch.setattr(node, "_gc", gc)
            registry = node.NodeRegistry()
            registry.configure_defaults()

            assert set(registry.all()) == {"pc-puissance", "mini-pc"}, profile
            assert registry.get("pc-puissance").role.value == "compute"
            assert registry.get("mini-pc").role.value == "head"
    finally:
        gc._runtime_override.clear()
        gc._runtime_override.update(original)


def test_boot_accepts_profile_without_changing_existing_arguments(monkeypatch):
    import core.gaia_common as gc
    import kernel.boot as boot

    captured = {}

    monkeypatch.setattr(gc, "load_cfg", lambda: {})
    monkeypatch.setattr(gc, "validate_config", lambda: [])
    monkeypatch.setattr(gc, "update_runtime_config", lambda values: captured.update(values))

    class _Kernel:
        state = "running"

        def __init__(self, root):
            self.root = root

        def boot(self, discover=True):
            self.discover = discover

    class _Audit:
        failures = []
        warnings = []

        def __init__(self, root):
            self.root = root

        def run(self):
            return True

    monkeypatch.setattr("kernel.kernel.Kernel", _Kernel)
    monkeypatch.setattr("kernel.audit.Gaialyzer", _Audit)
    monkeypatch.setattr("kernel.eventbus.reset_bus", lambda: None)
    monkeypatch.setattr("kernel.service.reset_registry", lambda: None)
    monkeypatch.setattr(boot, "acquire_boot_lock", lambda root: {"orphan_cleaned": False})

    result = boot.boot_os(root=os.getcwd(), discover=False, profile="tablet")

    assert result["success"] is True
    assert result["profile"] == "tablet"
    assert captured["device_profile"] == "tablet"
    assert captured["register_as_node"] is False
