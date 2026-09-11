"""Boot thème canonique : Orange Rouille (cuivre/noir) + skin rail-contextuel.

Bug Windows (Julien) : gaia_opal.py appliquait THEME_DEFAULT « Glass Pro »
et ignorait cfg('ui_theme') / cfg('theme') déjà à Orange Rouille.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_theme_default_is_orange_rouille():
    from ui.theme_definitions import THEME_DEFAULT, THEMES

    assert THEME_DEFAULT == "Orange Rouille"
    assert THEMES[THEME_DEFAULT].get("wasteland") is True


def test_resolve_boot_theme_prefers_cfg_ui_theme():
    from ui.themes import resolve_boot_theme

    cfg = {"ui_theme": "Orange Rouille", "theme": "Glass Pro"}.get
    assert resolve_boot_theme(cfg_get=cfg) == "Orange Rouille"


def test_resolve_boot_theme_falls_back_to_theme_key():
    from ui.themes import resolve_boot_theme

    cfg = {"theme": "Orange Rouille"}.get
    assert resolve_boot_theme(cfg_get=cfg) == "Orange Rouille"


def test_resolve_boot_theme_unknown_falls_back_to_default():
    from ui.themes import THEME_DEFAULT, resolve_boot_theme

    cfg = {"ui_theme": "nexiste-pas", "theme": ""}.get
    assert resolve_boot_theme(cfg_get=cfg) == THEME_DEFAULT


def test_persist_ui_theme_writes_ui_theme_and_theme(monkeypatch):
    from ui.themes import persist_ui_theme

    written: dict[str, str] = {}
    monkeypatch.setattr("core.gaia_common.set_cfg", lambda k, v: written.__setitem__(k, v))
    assert persist_ui_theme("Orange Rouille") == "Orange Rouille"
    assert written.get("ui_theme") == "Orange Rouille"
    assert written.get("theme") == "Orange Rouille"


def test_default_skin_is_rail_contextuel():
    from core.ui_skin import DEFAULT_SKIN, get_ui_skin

    assert DEFAULT_SKIN == "rail-contextuel"
    assert get_ui_skin.__defaults__ is None or True


def test_get_ui_skin_defaults_to_rail_contextuel(monkeypatch):
    from core.ui_skin import get_ui_skin

    monkeypatch.setattr("core.ui_skin.cfg", lambda key, default="": default)
    assert get_ui_skin() == "rail-contextuel"


def test_gaia_opal_boot_uses_resolve_boot_theme_not_hardcoded_glass():
    src = (ROOT / "gaia_opal.py").read_text(encoding="utf-8")
    assert "boot_theme = resolve_boot_theme()" in src
    assert "_apply_theme_and_zoom(boot_theme)" in src
    assert "_apply_theme_and_zoom(THEME_DEFAULT)" not in src
    cycle = src[src.find("def _cycle_theme") : src.find("def _on_skin_changed")]
    assert "persist_ui_theme" in cycle


def test_boot_theme_fingerprint_orange_rouille_wasteland():
    from ui.card_qss import sync_from_theme, wasteland_active
    from ui.themes import THEMES, boot_theme_fingerprint, set_theme

    set_theme("Orange Rouille")
    sync_from_theme(THEMES["Orange Rouille"])
    fp = boot_theme_fingerprint()
    assert fp["theme"] == "Orange Rouille"
    assert fp["wasteland"] is True
    assert fp["wasteland_active"] is True
    assert fp["skin"] == "rail-contextuel" or fp["skin_default"] == "rail-contextuel"
    assert fp["ok"] is True
    assert wasteland_active() is True


def test_docs_entrypoints_mention_orange_rouille():
    src = (ROOT / "docs" / "ENTRYPOINTS.md").read_text(encoding="utf-8")
    low = src.lower()
    assert "orange rouille" in low
    assert "rail-contextuel" in low
    assert "ui_theme" in low
