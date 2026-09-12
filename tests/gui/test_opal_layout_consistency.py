"""Cohérence layout / états Opal (erreurs Chat, Santé, smoke GaiaOpalWindow)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("GAIA_TEST_MODE", "1")
os.environ.setdefault("GAIA_BASE", str(ROOT))

_SKIP = os.environ.get("GAIA_SKIP_GUI_TESTS") == "1"
try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

if _PYQT6_OK:
    import bootstrap  # noqa: F401
    from PyQt6.QtWidgets import QApplication, QLabel

    _APP = QApplication.instance() or QApplication([])

pytestmark = pytest.mark.gui


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_v93_chat_error_not_fused_with_counter():
    from gaia_opal_v93 import ChatPage

    page = ChatPage(main_window=type("W", (), {"refresh_live_status": lambda *a, **k: None})())
    _APP.processEvents()
    raw = (
        "HTTPConnectionPool(host='127.0.0.1', port=11434): Max retries exceeded "
        "with url: /api/tags (Caused by NewConnectionError('x'))"
    )
    from core.ui_text import format_status_line

    page.status_label.setText(format_status_line(raw))
    page.char_count.setText("0 caractères")
    _APP.processEvents()
    assert "caractères" not in page.status_label.text()
    assert page.char_count.text() == "0 caractères"
    assert page.status_label.wordWrap()
    assert page.status_label.objectName() == "chat_status"
    assert page.char_count.objectName() == "chat_char_count"


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_v93_config_vram_is_separate_card():
    from gaia_opal_v93 import ConfigurationPage

    page = ConfigurationPage(main_window=None)
    _APP.processEvents()
    assert page.vram_info.objectName() == "vram_detail"
    assert page.devices_table.columnCount() == 4
    headers = [page.devices_table.horizontalHeaderItem(i).text() for i in range(4)]
    assert headers == ["Type", "Nom", "État", "Détail"]
    # pas de chevauchement : VRAM a une hauteur fixe, table a son propre stretch
    assert page.vram_info.height() >= 80
    page.refresh_timer.stop()


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_gaia_opal_window_nav_smoke():
    from gaia_opal import GaiaOpalWindow
    from apps.registry import panel_index

    win = GaiaOpalWindow(_APP, kernel_status={"kernel": "sim"})
    _APP.processEvents()
    assert win.expert_shell is not None
    for app_id in ("chat", "network", "creation_hub", "vision", "health"):
        idx = panel_index(app_id)
        assert idx >= 0
        win._switch_panel(idx)
        _APP.processEvents()
        assert win.panels.currentIndex() == idx
    checked = [b.text() for b in win.expert_shell.nav_two_tier._sub_btns if b.isChecked()]
    assert len(checked) <= 1
    for attr in ("_st_timer", "_pulse_timer"):
        t = getattr(win, attr, None)
        if t is not None:
            t.stop()
    win.expert_shell.stop_timers()
    win.close()
