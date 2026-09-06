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
