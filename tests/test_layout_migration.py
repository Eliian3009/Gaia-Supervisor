"""Tests migration layout — nouveaux hubs absents du layout persisté."""
from __future__ import annotations


def test_ensure_registry_apps_in_layout_merges_missing_hubs():
    from apps.registry import (
        _APPS,
        ensure_registry_apps_in_layout,
        panel_index,
        panel_order,
        set_panel_order,
    )

    old_ids = [a.app_id for a in _APPS if a.app_id not in (
        "gaia_hub", "creation_hub", "connection_hub", "settings", "notes", "contacts"
    )]
    set_panel_order(old_ids)
    assert panel_index("gaia_hub") < 0

    changed = ensure_registry_apps_in_layout()
    assert changed is True
    order = panel_order()
    assert "gaia_hub" in order
    assert panel_index("gaia_hub") >= 0
    assert len(order) == len(_APPS)

    # restore default order for other tests
    set_panel_order([])


def test_list_apps_cleared_layout_matches_static_registry():
    """Régression Windows : layout persisté (creation_hub @ 2) ≠ registre `_APPS`."""
    from apps.registry import _APPS, list_apps, set_panel_order

    polluted = ["cube", "gaia_hub", "creation_hub", "chat", "voice"]
    set_panel_order(polluted)
    assert [a.app_id for a in list_apps()][:5] == polluted
    assert list_apps()[2].app_id == "creation_hub"

    set_panel_order([])
    canonical = [spec.app_id for spec in _APPS]
    assert [a.app_id for a in list_apps()] == canonical
    assert canonical[2] == "chat"
