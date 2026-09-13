"""Onglet Open Notebook dans Documents — smoke offscreen, API down OK."""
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
    os.environ.setdefault("GAIA_SIM", "1")
    os.environ.setdefault("GAIA_TEST_MODE", "1")
    from PyQt6.QtWidgets import QApplication, QTabWidget

skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, "PyQt6 requis")

_QT_APP = None


def _app():
    global _QT_APP
    _QT_APP = QApplication.instance() or _QT_APP or QApplication([])
    return _QT_APP


class _DownClient:
    def health(self, timeout=2.0):
        return {"ok": False, "error": "Connection refused"}

    def ui_url(self):
        return "http://127.0.0.1:8502"

    def default_notebook_name(self):
        return "Gaia"

    def list_notebooks(self):
        return {"ok": False, "error": "Connection refused"}

    def ask(self, question, notebook_id=None):
        return {"ok": False, "error": "Connection refused"}


@skip_gui
@pytest.mark.gui
def test_rag_panel_keeps_local_tabs_and_adds_open_notebook():
    _app()
    from apps.rag.panel import RagPanel

    panel = RagPanel(open_notebook_client=_DownClient())
    try:
        tabs = panel.findChild(QTabWidget)
        assert tabs is not None
        titles = [tabs.tabText(i) for i in range(tabs.count())]
        assert any("Importer" in t for t in titles)
        assert any("Rechercher" in t for t in titles)
        assert any("Chat" in t for t in titles)
        assert any("Open Notebook" in t for t in titles)
        assert hasattr(panel, "search_input")
        assert hasattr(panel, "search_results")
        assert callable(panel._search)
        assert hasattr(panel, "onb_status_label")
        panel._refresh_open_notebook_status()
        assert "Hors ligne" in panel.onb_status_label.text() or "test" in panel.onb_status_label.text().lower()
        panel._ask_onb()
        panel.onb_ask_input.setText("ping")
        panel._ask_onb()
        assert "RAG local" in panel.onb_ask_result.toPlainText() or "injoignable" in panel.onb_ask_result.toPlainText().lower()
    finally:
        panel.deleteLater()


@skip_gui
@pytest.mark.gui
def test_build_panel_rag_survives_without_docker():
    _app()
    from apps.rag.panel import build_panel

    panel = build_panel()
    try:
        assert panel is not None
        panel.refresh()
        assert hasattr(panel, "onb_fallback")
    finally:
        panel.deleteLater()
