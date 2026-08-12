"""Tests des 5 concepts UI unifiée."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_SIM", "1")


def test_list_five_concepts():
    from skin_interface_unifiee import list_concepts

    concepts = list_concepts()
    assert len(concepts) == 5
    slugs = {c.slug for c in concepts}
    assert slugs == {
        "chat-first",
        "hub-tuiles",
        "rail-contextuel",
        "onglets-recherche",
        "flux-unique",
    }
    for c in concepts:
        assert c.accent.startswith("#")


def test_ui_concept_persistence(monkeypatch):
    from core.ui_concept import CONCEPT_DEFAULT, get_ui_concept, set_ui_concept

    monkeypatch.delenv("GAIA_UI_CONCEPT", raising=False)
    set_ui_concept("flux-unique")
    assert get_ui_concept() == "flux-unique"
    set_ui_concept("invalid")
    assert get_ui_concept() == CONCEPT_DEFAULT


@pytest.mark.skipif(os.environ.get("GAIA_SKIP_GUI_TESTS") == "1", reason="GUI off")
def test_apply_all_concepts_on_shell():
    pytest.importorskip("PyQt6")
    from PyQt6.QtWidgets import QApplication

    import gaia_opal
    from core.ui_concept import CONCEPT_SLUGS

    app = QApplication.instance() or QApplication([])
    win = gaia_opal.GaiaOpalWindow(app)
    app.processEvents()
    shell = win.expert_shell
    for slug in CONCEPT_SLUGS:
        shell.apply_ui_concept(slug, persist=False)
        app.processEvents()
        assert shell._current_concept == slug
    win.close()
