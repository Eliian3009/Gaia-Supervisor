"""Tests colonne d'état système (StatusColumn)."""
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
    import bootstrap  # noqa: F401 — path core/modules

    from PyQt6.QtWidgets import QApplication

    _APP = QApplication.instance() or QApplication([])

skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, "PyQt6 requis")


@skip_gui
@pytest.mark.gui
def test_status_column_builds_and_polls():
    from ui.status_column import StatusColumn

    col = StatusColumn(ping_fn=lambda ip, timeout=0.5: False)
    col.show()
    col.refresh_all()
    _APP.processEvents()
    assert col.WIDTH == 300
    assert "CPU" in col._cpu_row._lbl.text()
    col.stop_timers()


@skip_gui
@pytest.mark.gui
def test_status_card_toggle_and_summary():
    from ui.status_column import StatusCard

    card = StatusCard("📶", "Réseau", "network")
    card.set_summary("Wi-Fi connecté")
    card.set_status("ok")
    assert card._summary is not None
    assert "connecté" in card._summary.text()
    card._toggle()
    assert not card._expanded
    card._toggle()
    assert card._expanded


@skip_gui
@pytest.mark.gui
def test_metric_row_value():
    from ui.status_column import MetricRow

    row = MetricRow("⚡", "CPU")
    row.set_value(42)
    assert row._bar.value() == 42
    assert row._pct.text() == "42%"
    row.set_value(None, extra="N/A")
    assert row._pct.text() == "N/A"


@skip_gui
@pytest.mark.gui
def test_module_requested_signal():
    from ui.status_column import StatusColumn

    col = StatusColumn(ping_fn=lambda ip, timeout=0.5: False)
    seen: list[str] = []
    col.module_requested.connect(seen.append)
    col.module_requested.emit("network")
    assert seen == ["network"]
    col.stop_timers()


@skip_gui
@pytest.mark.gui
def test_collect_resources_returns_shape():
    from ui.status_column import StatusColumn

    col = StatusColumn(ping_fn=lambda ip, timeout=0.5: False)
    data = col._collect_resources()
    assert "cpu" in data
    assert "ram" in data
    assert "disk_text" in data
    col.stop_timers()
