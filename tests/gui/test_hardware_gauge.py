"""Tests jauges matériel (ArcGauge, NpuMonitorCard)."""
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
    import bootstrap  # noqa: F401

    from PyQt6.QtWidgets import QApplication

    _APP = QApplication.instance() or QApplication([])

skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, "PyQt6 requis")


@skip_gui
@pytest.mark.gui
def test_arc_gauge_value():
    from ui.hardware_gauge import ArcGauge

    g = ArcGauge(64)
    g.set_value(42)
    assert g._value == 42
    g.set_value(None)
    assert g._value is None


@skip_gui
@pytest.mark.gui
def test_npu_monitor_card():
    from ui.hardware_gauge import NpuMonitorCard

    card = NpuMonitorCard()
    card.set_values(0, 733)
    assert card._gauge._value == 0
    assert "733" in card._freq._value.text()
