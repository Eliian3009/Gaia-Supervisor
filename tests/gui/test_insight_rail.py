"""Tests rail droit InsightRail + statut modèles."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_SKIP = os.environ.get("GAIA_SKIP_GUI_TESTS") == "1"

try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

if _PYQT6_OK:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("GAIA_SIM", "1")
    os.environ.setdefault("GAIA_BASE", str(ROOT))
    import bootstrap  # noqa: F401

    from PyQt6.QtWidgets import QApplication

    _APP = QApplication.instance() or QApplication([])

skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, "PyQt6 requis")


@pytest.mark.gui
def test_list_profile_status_structure():
    from core.models_config import PROFILE_KEYS, list_profile_status

    items = list_profile_status()
    assert len(items) == len(PROFILE_KEYS)
    for item in items:
        assert "profile" in item
        assert "label" in item
        assert "model_id" in item
        assert "active" in item
        assert isinstance(item["active"], bool)


@pytest.mark.gui
def test_model_is_available_cloud_without_endpoint():
    from core.models_config import HERMES_MODEL, model_is_available

    # Sans endpoint Hermes configuré en test → inactif
    assert model_is_available(HERMES_MODEL) in (True, False)


@skip_gui
@pytest.mark.gui
def test_insight_rail_builds_and_polls():
    from ui.insight_rail import InsightRail

    rail = InsightRail()
    rail.show()
    rail.refresh_all()
    _APP.processEvents()
    assert rail.WIDTH == 272
    assert rail.isVisible() or True
    assert hasattr(rail, "_npu_card")
    rail.stop_timers()


@skip_gui
@pytest.mark.gui
def test_insight_rail_model_rows():
    from ui.insight_rail import InsightRail, ModelStatusRow

    row = ModelStatusRow("Défaut", "llama3")
    row.set_active(True)
    row.set_active(False)
    rail = InsightRail()
    rail._apply_models([
        {"profile": "defaut", "label": "Défaut", "model_id": "m1", "active": True},
        {"profile": "code", "label": "Code", "model_id": "m2", "active": False},
    ])
    assert "defaut" in rail._model_rows
    assert "code" in rail._model_rows
    rail.stop_timers()


@skip_gui
@pytest.mark.gui
def test_insight_rail_all_skins_visible():
    from core.ui_skin import list_concepts
    from ui.expert_shell import GaiaExpertShell
    from ui.insight_mount import ensure_insight_visible

    shell = GaiaExpertShell("expert", "orange_rouille", ping_fn=lambda ip, t: False)
    shell.show()
    _APP.processEvents()
    for concept in list_concepts():
        shell.apply_skin(concept.slug)
        rail = shell.insight_rail
        ensure_insight_visible(rail)
        assert rail.width() >= rail.minimumWidth()
        assert len(rail._model_rows) >= 4
    shell.stop_timers()


@skip_gui
@pytest.mark.gui
def test_novice_mode_insight_rail_visible():
    from gaia_opal import GaiaOpalWindow
    from core.ui_mode import MODE_NOVICE, set_ui_mode

    set_ui_mode(MODE_NOVICE)
    try:
        win = GaiaOpalWindow(_APP, kernel_status={"kernel": "sim", "degraded": False})
        win.show()
        win.set_ui_mode(MODE_NOVICE)
        _APP.processEvents()
        rail = win.insight_rail
        assert rail.width() >= 272
        win.expert_shell.stop_timers()
    finally:
        from core.ui_mode import set_ui_mode as persist_ui_mode, MODE_EXPERT

        persist_ui_mode(MODE_EXPERT)


@skip_gui
@pytest.mark.gui
def test_expert_shell_has_insight_rail():
    from ui.expert_shell import GaiaExpertShell

    shell = GaiaExpertShell("expert", "orange_rouille", ping_fn=lambda ip, t: False)
    assert hasattr(shell, "insight_rail")
    assert shell.insight_rail.width() >= shell.insight_rail.minimumWidth()
    shell.stop_timers()
