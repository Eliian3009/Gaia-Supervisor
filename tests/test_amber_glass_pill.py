"""Tests boutons verre ambre (pilules rectangulaires)."""
from __future__ import annotations

import pytest


@pytest.fixture
def app():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def test_amber_glass_pill_renders(app):
    from ui.amber_glass_pill import AmberGlassPillButton

    btn = AmberGlassPillButton("Ga-ia", "#c87840", radius=14)
    btn.resize(90, 30)
    btn.show()
    app.processEvents()
    pm = btn.grab()
    assert not pm.isNull()
    assert pm.width() > 0


def test_amber_glass_active_idle_contours(app):
    """Vérifie que les états active (checked) et idle ont des teintes et contours distincts."""
    from ui.amber_glass_pill import AmberGlassPillButton
    from ui.themes import set_theme

    set_theme("Copper Console")
    idle_btn = AmberGlassPillButton("", radius=12)
    idle_btn.resize(80, 28)
    idle_btn.setChecked(False)
    idle_btn.show()

    active_btn = AmberGlassPillButton("", radius=12)
    active_btn.resize(80, 28)
    active_btn.setChecked(True)
    active_btn.show()
    app.processEvents()

    img_idle = idle_btn.grab().toImage()
    img_active = active_btn.grab().toImage()

    # Centre des boutons (pixels différents entre fond ambre actif et verre fumé idle)
    c_idle = img_idle.pixelColor(40, 14)
    c_active = img_active.pixelColor(40, 14)
    assert c_idle != c_active
    # En actif, la luminance/composante rouge est plus marquée qu'en idle
    assert c_active.red() > c_idle.red()


def test_controls_and_switches_render(app):
    """Vérifie le rendu des switches et contrôles sculptés."""
    from ui.controls import ModeSwitch, ToggleSwitch
    from ui.amber_glass_pill import make_send_button

    ms = ModeSwitch()
    ms.resize(168, 36)
    ms.show()
    ts = ToggleSwitch()
    ts.resize(46, 26)
    ts.show()
    sb = make_send_button()
    sb.show()
    app.processEvents()

    assert not ms.grab().isNull()
    assert not ts.grab().isNull()
    assert not sb.grab().isNull()




def test_agent_rail_uses_theme_tokens_without_rainbow(app):
    """Vérifie que l'agent rail et ses pilules dérivent du thème actif et n'injectent pas d'accents arc-en-ciel."""
    from ui.shell_chrome import AgentRail
    from ui.themes import get_t, set_theme

    set_theme("Copper Console")
    rail = AgentRail()
    rail.show()
    app.processEvents()

    t = get_t()
    theme_accent = t["accent"].lower()

    # Les boutons du rail doivent tous être initialisés avec des couleurs cohérentes avec le thème actif
    for aid, pill in rail._buttons.items():
        accent_hex = pill._accent.name().lower()
        # Dans Copper Console, l'accent est unifié ou dérivé des tokens cuivre
        assert accent_hex == theme_accent, f"Agent pill {aid} has accent {accent_hex} instead of theme {theme_accent}"



def test_agent_rail_uses_amber_pills(app):
    from ui.amber_glass_pill import AmberGlassPillButton
    from ui.shell_chrome import AgentRail

    rail = AgentRail()
    rail.show()
    app.processEvents()
    assert all(isinstance(b, AmberGlassPillButton) for b in rail._buttons.values())


def test_agent_tokens_legacy_colors_in_standard_theme_and_unified_in_copper(app):
    """Vérifie que les couleurs legacy per-agent sont préservées dans les thèmes classiques, et unifiées dans Copper/Wasteland/Minimal/Leather."""
    from ui.agent_tokens import AGENT_COLORS, color_for_agent
    from ui.themes import get_t, set_theme

    # 1. Thème classique non-copper, non-wasteland, non-minimal, non-leather (ex: Claude Sepia)
    set_theme("Claude Sepia")
    t_sepia = get_t()
    assert not (t_sepia.get("wasteland") or t_sepia.get("minimal") or t_sepia.get("leather"))
    c_know = color_for_agent("knowledge")
    c_creat = color_for_agent("creative")
    assert c_know == AGENT_COLORS["knowledge"]
    assert c_creat == AGENT_COLORS["creative"]
    assert c_know != c_creat

    # 2. Thème Copper Console (minimal & wasteland) : unifié sur l'accent de thème
    set_theme("Copper Console")
    t_copper = get_t()
    assert color_for_agent("knowledge") == t_copper["accent"]
    assert color_for_agent("creative") == t_copper["accent"]


def test_module_chips_amber_glass(app):
    from ui.amber_glass_pill import AmberGlassPillButton
    from ui.shell_chrome import ModuleChipBar

    bar = ModuleChipBar()
    bar.show()
    app.processEvents()
    assert len(bar._chip_group) >= 1
    assert all(isinstance(c, AmberGlassPillButton) for c in bar._chip_group)
