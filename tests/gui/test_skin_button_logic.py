"""Cohérence logique des boutons SkinSelector et apply_skin_layout."""
from __future__ import annotations

import pytest

# Chrome homogène : rail gauche visible, barres horizontales masquées, hauteurs 42/42
LAYOUT_MATRIX = {
    "chat-first": (False, 42, 42, False),
    "hub-tuiles": (False, 42, 42, False),
    "rail-contextuel": (False, 42, 42, False),
    "onglets-recherche": (False, 42, 42, False),
    "flux-unique": (False, 42, 42, False),
}


@pytest.fixture(autouse=True)
def reset_runtime_config():
    from core import gaia_common as gc

    gc._runtime_override.clear()
    yield
    gc._runtime_override.clear()


@pytest.fixture
def app():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


@pytest.fixture
def shell(app, tmp_path, monkeypatch):
    from core import gaia_common as gc
    from ui.expert_shell import GaiaExpertShell

    cfg_file = tmp_path / "config" / "gaia.json"
    cfg_file.parent.mkdir(parents=True)
    cfg_file.write_text('{"ui_skin":"rail-contextuel"}', encoding="utf-8")
    monkeypatch.setattr(gc, "GAIA_BASE", tmp_path)
    monkeypatch.setattr(gc, "CONFIG_PATH", cfg_file)

    sh = GaiaExpertShell("expert", "Gaia Minimal")
    sh.show()
    app.processEvents()
    return sh


@pytest.mark.gui
def test_skin_selector_has_five_exclusive_buttons(shell, app):
    from core.ui_skin import list_concepts

    sel = shell.skin_selector
    concepts = list_concepts()
    assert len(sel._buttons) == 5
    for i, concept in enumerate(concepts):
        btn = sel._buttons[concept.slug]
        assert btn.objectName() == f"skin_btn_{concept.slug}"
        from ui.skin_icons import has_skin_icon

        assert has_skin_icon(concept.slug)
        assert sel.layout().itemAt(i + 1).widget() is btn


@pytest.mark.gui
def test_click_emits_skin_changed_and_updates_layout(shell, app):
    from core.ui_skin import list_concepts

    sel = shell.skin_selector
    received: list[str] = []
    sel.skin_changed.connect(received.append)

    for concept in list_concepts():
        received.clear()
        sel._buttons[concept.slug].click()
        app.processEvents()
        assert received == [concept.slug]
        assert sel.get_selected_slug() == concept.slug
        _assert_layout(shell, concept.slug)


@pytest.mark.gui
def test_reclick_same_button_does_not_reemit(shell, app):
    sel = shell.skin_selector
    received: list[str] = []
    sel.skin_changed.connect(received.append)

    sel._buttons["chat-first"].click()
    app.processEvents()
    assert received == ["chat-first"]

    received.clear()
    sel._buttons["chat-first"].click()
    app.processEvents()
    assert received == []


@pytest.mark.gui
def test_only_one_button_checked_at_a_time(shell, app):
    from core.ui_skin import list_concepts

    for concept in list_concepts():
        shell.skin_selector._buttons[concept.slug].click()
        app.processEvents()
        checked = [s for s, b in shell.skin_selector._buttons.items() if b.isChecked()]
        assert checked == [concept.slug]


@pytest.mark.gui
def test_invalid_slug_falls_back_to_recommended(shell, app):
    from core.ui_skin import get_recommended

    sel = shell.skin_selector
    recommended = get_recommended().slug
    sel.select_skin("slug-inexistant")
    app.processEvents()
    assert sel.get_selected_slug() == recommended
    assert sel._buttons[recommended].isChecked()


@pytest.mark.gui
def test_apply_skin_without_emit(shell, app):
    sel = shell.skin_selector
    received: list[str] = []
    shell.skin_changed.connect(received.append)

    shell.apply_skin("flux-unique")
    app.processEvents()

    assert sel.get_selected_slug() == "flux-unique"
    assert received == []
    _assert_layout(shell, "flux-unique")


@pytest.mark.gui
def test_expert_shell_skin_changed_propagates(shell, app):
    received: list[str] = []
    shell.skin_changed.connect(received.append)

    shell.skin_selector._buttons["hub-tuiles"].click()
    app.processEvents()

    assert received == ["hub-tuiles"]
    _assert_layout(shell, "hub-tuiles")


@pytest.mark.gui
def test_gaia_opal_status_bar_on_skin_change(app, tmp_path, monkeypatch):
    from core import gaia_common as gc
    from core.ui_skin import get_concept
    from gaia_opal import GaiaOpalWindow

    cfg_file = tmp_path / "config" / "gaia.json"
    cfg_file.parent.mkdir(parents=True)
    cfg_file.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(gc, "GAIA_BASE", tmp_path)
    monkeypatch.setattr(gc, "CONFIG_PATH", cfg_file)
    monkeypatch.setenv("GAIA_FORCE_UI_MODE", "expert")

    win = GaiaOpalWindow(app, kernel_status={"kernel": "sim"})
    win.show()
    app.processEvents()
    try:
        slug = "onglets-recherche"
        win.expert_shell.skin_selector._buttons[slug].click()
        app.processEvents()

        variant = get_concept(slug)
        assert variant is not None
        assert variant.title in win.statusBar().currentMessage()
    finally:
        if hasattr(win, "expert_shell"):
            win.expert_shell.stop_timers()
        win.close()
        win.deleteLater()
        app.processEvents()


@pytest.mark.gui
def test_layout_matrix_all_concepts(shell, app):
    from core.ui_skin import list_concepts
    from ui.skin_layouts import apply_skin_layout

    for concept in list_concepts():
        apply_skin_layout(shell, concept.slug)
        app.processEvents()
        _assert_layout(shell, concept.slug)


@pytest.mark.gui
def test_stage_accent_matches_concept(shell, app):
    from ui.insight_mount import accent_hex
    from ui.skin_layouts import apply_skin_layout

    slug = "hub-tuiles"
    apply_skin_layout(shell, slug)
    app.processEvents()
    assert accent_hex() in shell._stage_host.styleSheet()


def _assert_layout(shell, slug: str) -> None:
    from core.ui_skin import get_concept

    variant = get_concept(slug)
    assert variant is not None
    mod_vis, mod_h, rail_h, combo_vis = LAYOUT_MATRIX[slug]
    assert shell.module_bar.isVisible() == mod_vis, slug
    assert not shell.agent_rail.isVisible(), slug
    assert not shell.nav_two_tier.isVisible(), slug
    assert shell.expert_sidebar.isVisible() == bool(getattr(shell, "_nav_visible", True)), slug
    assert shell.module_bar.minimumHeight() == mod_h, slug
    assert shell.agent_rail.minimumHeight() == rail_h, slug
    assert shell.header.agent_combo.isVisible() == combo_vis, slug
    assert variant.title in shell.skin_selector.toolTip() or "Thème d'accent" in shell.skin_selector.toolTip()
