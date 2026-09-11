"""Tests des 5 concepts d'interface unifiée."""
from __future__ import annotations
import pytest


@pytest.mark.gui
def test_list_concepts_count():
    from core.ui_skin import list_concepts

    assert len(list_concepts()) == 5


@pytest.mark.gui
def test_get_concept_slugs():
    from core.ui_skin import get_concept

    for slug in ("chat-first", "hub-tuiles", "rail-contextuel", "onglets-recherche", "flux-unique"):
        assert get_concept(slug) is not None


@pytest.mark.gui
def test_ui_skin_persist(tmp_path, monkeypatch):
    from core import gaia_common as gc
    from core.ui_skin import get_ui_skin, set_ui_skin

    cfg_file = tmp_path / "config" / "gaia.json"
    cfg_file.parent.mkdir(parents=True)
    cfg_file.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(gc, "GAIA_BASE", tmp_path)
    monkeypatch.setattr(gc, "CONFIG_PATH", cfg_file)

    assert set_ui_skin("chat-first") == "chat-first"
    assert get_ui_skin() == "chat-first"


@pytest.mark.gui
def test_apply_skin_layout_expert_shell():
    from PyQt6.QtWidgets import QApplication

    from core.ui_skin import list_concepts
    from ui.expert_shell import GaiaExpertShell
    from ui.skin_layouts import apply_skin_layout

    app = QApplication.instance() or QApplication([])
    shell = GaiaExpertShell("expert", "Gaia Minimal", ping_fn=lambda _ip, _timeout=0.5: False)
    shell.show()
    app.processEvents()
    try:
        for concept in list_concepts():
            apply_skin_layout(shell, concept.slug)
            app.processEvents()
            # Produit : rail gauche, pas barres horizontales (module_bar / NavTwoTier)
            assert not shell.module_bar.isVisible(), concept.slug
            assert not shell.nav_two_tier.isVisible(), concept.slug
            assert shell.expert_sidebar.isVisible(), concept.slug
            assert shell.module_bar.minimumHeight() >= 38, concept.slug
    finally:
        shell.stop_timers()
        shell.close()
        app.processEvents()
