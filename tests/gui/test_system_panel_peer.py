"""Régression Windows : SystemPanel ne doit pas bloquer le thread UI / pytest.

Stack réelle (main @ 1a017ef) :
  tests/gui/test_modules_validation.py::test_expert_window_switches_all_modules
  → win.switch_app_by_id('system') → _build_panel_at
  → apps/system_panel/panel.py __init__ → refresh()
  → obs.snapshot(include_peer=True) → peer_status() → urllib urlopen
  → socket.connect hang → pytest-timeout 25s (timeout-method=thread).
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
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
    os.environ.setdefault("GAIA_TEST_MODE", "1")
    from PyQt6.QtWidgets import QApplication

skip_gui = pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")

_QT_APP = None


def _app():
    global _QT_APP
    _QT_APP = QApplication.instance() or _QT_APP or QApplication([])
    return _QT_APP


@skip_gui
@pytest.mark.gui
def test_system_panel_init_does_not_call_snapshot_with_peer(monkeypatch):
    """__init__/refresh ne doit pas appeler snapshot(include_peer=True) sur le thread UI."""
    _app()
    from core import observability as obs

    seen = []

    def tracking_snapshot(include_peer=True):
        seen.append(bool(include_peer))
        if include_peer:
            time.sleep(2.5)
        return {
            "ok": True,
            "global": "degrade",
            "local": {"ok": True, "systems": {}, "latencies": {}},
            "peer": {"ok": False, "state": "down", "peer": "10.0.0.2", "port": 8701},
        }

    monkeypatch.setattr(obs, "snapshot", tracking_snapshot)
    from apps.system_panel.panel import SystemPanel

    t0 = time.perf_counter()
    panel = SystemPanel()
    dt = time.perf_counter() - t0
    try:
        assert dt < 0.8, f"SystemPanel.__init__ a attendu le peer: {dt:.2f}s"
        assert True not in seen, (
            "SystemPanel a appelé snapshot(include_peer=True) sur le thread UI "
            f"(appels={seen})"
        )
    finally:
        panel.deleteLater()
        _app().processEvents()


@skip_gui
@pytest.mark.gui
def test_system_panel_construct_skips_peer_http(monkeypatch):
    """Même chemin que switch_app('system') : zéro urlopen / HTTPConnection."""
    import http.client
    import urllib.request

    _app()
    hits = []

    def boom(*_a, **_k):
        hits.append("net")
        raise AssertionError("HTTP peer interdit en construisant SystemPanel")

    monkeypatch.setattr(urllib.request, "urlopen", boom)
    monkeypatch.setattr(http.client, "HTTPConnection", boom)
    from apps.system_panel.panel import SystemPanel

    t0 = time.perf_counter()
    panel = SystemPanel()
    dt = time.perf_counter() - t0
    try:
        assert hits == [], hits
        assert dt < 2.0, f"construct SystemPanel trop lent: {dt:.2f}s"
    finally:
        panel.deleteLater()
        _app().processEvents()
