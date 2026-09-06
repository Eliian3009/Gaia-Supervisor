"""Tests des icônes SVG des concepts UI."""
from __future__ import annotations

import pytest


@pytest.fixture
def app():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


@pytest.mark.gui
def test_all_skin_icons_exist(app):
    from core.ui_skin import list_concepts
    from ui.skin_icons import has_skin_icon, render_skin_pixmap

    for concept in list_concepts():
        assert has_skin_icon(concept.slug)
        pm = render_skin_pixmap(concept.slug, concept.accent, 28)
        assert not pm.isNull()
        assert pm.width() == 28


@pytest.mark.gui
def test_skin_icon_filled_variant(app):
    from ui.skin_icons import render_skin_pixmap

    pm = render_skin_pixmap("rail-contextuel", "#f09040", 32, filled=True, on_accent="#1a1614")
    assert not pm.isNull()


@pytest.mark.gui
def test_amber_glass_icon_button(app):
    from ui.amber_glass_pill import AmberGlassIconButton

    btn = AmberGlassIconButton("⚡", radius=10)
    btn.resize(34, 34)
    btn.show()
    app.processEvents()
    assert not btn.grab().isNull()
