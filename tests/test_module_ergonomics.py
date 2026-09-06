"""Tests module_ergonomics — comparaison et navigation simple."""
from __future__ import annotations

from core.module_ergonomics import (
    compare_by_tier,
    comparison_matrix,
    get_ergonomics,
    list_ergonomics,
    nav_groups_simple,
)


def test_list_ergonomics_count():
    from apps.registry import APP_COUNT

    mods = list_ergonomics()
    assert len(mods) == APP_COUNT
    ids = {m.app_id for m in mods}
    assert len(ids) == APP_COUNT


def test_comparison_matrix_rows():
    from apps.registry import APP_COUNT

    rows = comparison_matrix()
    assert len(rows) == APP_COUNT
    assert all("title" in r and "complexity" in r for r in rows)


def test_get_ergonomics_known():
    m = get_ergonomics("dreams")
    assert m is not None
    assert m.tier == "creer"
    assert len(m.primary_actions) >= 2


def test_compare_by_tier_covers_all():
    from apps.registry import APP_COUNT

    grouped = compare_by_tier()
    total = sum(len(v) for v in grouped.values())
    assert total == APP_COUNT


def test_nav_groups_simple():
    groups = nav_groups_simple()
    assert len(groups) >= 5
    for emoji, short, ids in groups:
        assert emoji
        assert short
        assert ids
