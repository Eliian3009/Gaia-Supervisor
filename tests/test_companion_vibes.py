"""Tests core.companion_vibes."""
from __future__ import annotations

from core.companion_vibes import (
    COMPANION_VIBES,
    default_vibe,
    get_vibe,
    list_vibes,
    market_comparison_rows,
)


def test_list_vibes_non_empty():
    vibes = list_vibes()
    assert len(vibes) >= 10
    assert vibes[0].id == "discover"


def test_get_vibe():
    v = get_vibe("voice_image")
    assert v is not None
    assert v.emoji == "🎙️"
    assert len(v.suggestions) >= 3
    assert get_vibe("unknown") is None


def test_default_vibe():
    assert default_vibe().id == "discover"


def test_market_comparison_excludes_discover():
    rows = market_comparison_rows()
    assert len(rows) == len(COMPANION_VIBES) - 1
    assert all("Gaia :" in r[2] for r in rows)


def test_all_vibes_have_modules_and_suggestions():
    for v in COMPANION_VIBES:
        assert v.gaia_modules
        assert v.suggestions
        assert v.label
