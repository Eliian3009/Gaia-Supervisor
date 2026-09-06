"""Tests widgets UI — switch mode."""
from __future__ import annotations

import os
import unittest
import pytest

_SKIP = os.environ.get("GAIA_SKIP_GUI_TESTS") == "1"

try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

if _PYQT6_OK:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication

    _APP = QApplication.instance() or QApplication([])

skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, "PyQt6 requis")


@skip_gui
@pytest.mark.gui
def test_mode_switch_defaults_novice():
    from core.ui_mode import MODE_EXPERT, MODE_NOVICE
    from ui.controls import ModeSwitch

    sw = ModeSwitch(MODE_NOVICE)
    assert sw.mode() == MODE_NOVICE
    sw.set_mode(MODE_EXPERT)
    assert sw.mode() == MODE_EXPERT
    sw.sync_mode(MODE_NOVICE)
    assert sw.mode() == MODE_NOVICE


@skip_gui
@pytest.mark.gui
def test_toggle_switch_checked():
    from ui.controls import ToggleSwitch

    t = ToggleSwitch(False)
    assert not t.isChecked()
    t.setChecked(True)
    assert t.isChecked()
    t.block_sync(False)
    assert not t.isChecked()
