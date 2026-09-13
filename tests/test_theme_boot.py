"""Thème de boot Ga-iA-Opal-V0.1 — Orange Rouille, pas Glass Pro."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_theme_default_is_orange_rouille_not_glass_pro():
    from ui.theme_definitions import THEME_DEFAULT, THEMES

    assert THEME_DEFAULT == "Orange Rouille"
    assert THEME_DEFAULT != "Glass Pro"
    assert "Orange Rouille" in THEMES
    assert THEMES["Orange Rouille"].get("wasteland") is True


def test_typography_prefers_inter():
    from ui.ui_typography import FONT_PREFERENCE, organic_family_css

    assert FONT_PREFERENCE[0] == "Inter"
    css = organic_family_css()
    assert "Inter" in css
