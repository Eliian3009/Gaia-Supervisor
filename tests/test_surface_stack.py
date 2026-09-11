"""Tests pile de surfaces Wasteland homogène."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_canvas_has_texture_url_only_once():
    from ui.card_styles import canvas_background_qss, sync_from_theme
    from ui.themes import THEMES, set_theme

    set_theme("Orange Rouille")
    sync_from_theme(THEMES["Orange Rouille"])
    canvas = canvas_background_qss(THEMES["Orange Rouille"])
    assert "background-image" in canvas
    assert "background-attachment: fixed" in canvas


def test_cards_use_glass_without_texture():
    from ui.card_qss import _rebuild_card_qss as sync_card_qss, sync_from_theme
    from ui.color_constants import CARD_QSS as _CARD_QSS  # noqa: F401 — réexport
    from ui.themes import THEMES, set_theme

    set_theme("Orange Rouille")
    sync_from_theme(THEMES["Orange Rouille"])
    CARD_QSS = sync_card_qss()
    assert "background-image" not in CARD_QSS
    assert "rgba(" in CARD_QSS


def test_shell_glass_no_duplicate_texture():
    from ui.card_styles import shell_qss, sync_from_theme
    from ui.themes import THEMES, set_theme

    set_theme("Orange Rouille")
    t = THEMES["Orange Rouille"]
    sync_from_theme(t)
    qss = shell_qss(t["panel"], t["line"])
    assert qss.count("background-image") == 0
    assert "expert_sidebar" in qss
