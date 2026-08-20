"""Tests pile de surfaces Wasteland homogène."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_canvas_has_texture_url_only_once(monkeypatch):
    from ui import card_styles
    from ui.themes import THEMES, set_theme
    from ui.widgets import wasteland_textures

    monkeypatch.setattr(
        wasteland_textures,
        "ensure_textures",
        lambda _theme: {"master": "/tmp/copper-console-canvas.png"},
    )

    set_theme("Copper Console")
    card_styles.sync_from_theme(THEMES["Copper Console"])
    canvas = card_styles.canvas_background_qss(THEMES["Copper Console"])
    assert canvas.count("background-image") == 1
    assert "background-attachment: fixed" in canvas
    assert "background-image" not in card_styles.CARD_QSS


def test_cards_use_glass_without_texture():
    from ui import card_styles
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    card_styles.sync_from_theme(THEMES["Copper Console"])
    assert "background-image" not in card_styles.CARD_QSS
    assert "rgba(" in card_styles.CARD_QSS


def test_shell_glass_no_duplicate_texture():
    from ui.card_styles import shell_qss, sync_from_theme
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    t = THEMES["Copper Console"]
    sync_from_theme(t)
    qss = shell_qss(t["panel"], t["line"])
    assert qss.count("background-image") == 0
    assert "expert_sidebar" in qss
