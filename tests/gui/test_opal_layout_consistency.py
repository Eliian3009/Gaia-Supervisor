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
def test_v93_live_ollama_refused_is_offline_not_stale():
    """Terrain : connexion refusée → ÉTAT LIVE et Accueil ≠ En ligne."""
    from unittest.mock import patch

    from gaia_opal_v93 import GaiaOpalWindow

    offline = {
        "ok": False,
        "name": "Ollama",
        "label": "Hors ligne",
        "models": [],
        "error": "Ollama injoignable (127.0.0.1:11434)",
        "host": "127.0.0.1",
        "port": 11434,
        "fresh": True,
    }
    with patch("gaia_opal_v93.live_services", return_value=[
        offline,
        {"ok": False, "name": "Qdrant", "label": "Inactif"},
        {"ok": False, "name": "Mini-PC", "label": "Hors ligne"},
        {"ok": True, "name": "Réseau", "label": "Local"},
    ]):
        win = GaiaOpalWindow()
        _APP.processEvents()
    _icon, state = win._live_rows["Ollama"]
    assert state.text() == "Hors ligne"
    assert "En ligne" not in state.text()
    assert "En ligne" not in win.accueil_page.ollama_header.text()
    assert "Hors ligne" in win.accueil_page.ollama_header.text()
    win._live_timer.stop()
    win.config_page.refresh_timer.stop()
    win.close()


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_v93_refresh_ignores_injected_stale_online_snap():
    """Chat ne doit plus recoller un ancien snap « En ligne » sur ÉTAT LIVE."""
    from unittest.mock import patch

    from gaia_opal_v93 import GaiaOpalWindow

    offline = {
        "ok": False,
        "name": "Ollama",
        "label": "Hors ligne",
        "models": [],
        "error": "Ollama injoignable (127.0.0.1:11434)",
        "host": "127.0.0.1",
        "port": 11434,
        "fresh": True,
    }
    services = [
        offline,
        {"ok": False, "name": "Qdrant", "label": "Inactif"},
        {"ok": False, "name": "Mini-PC", "label": "Hors ligne"},
        {"ok": True, "name": "Réseau", "label": "Local"},
    ]
    with patch("gaia_opal_v93.live_services", return_value=services):
        win = GaiaOpalWindow()
        _APP.processEvents()
        win.refresh_live_status(
            ollama_snap={
                "ok": True,
                "label": "En ligne",
                "models": [{"name": "stale"}],
            }
        )
        _APP.processEvents()
    _icon, state = win._live_rows["Ollama"]
    assert state.text() == "Hors ligne"
    assert "En ligne" not in win.accueil_page.ollama_header.text()
    win._live_timer.stop()
    win.config_page.refresh_timer.stop()
    win.close()


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_v93_chat_and_live_match_when_tags_refused():
    """Même sonde /api/tags : Chat et ÉTAT LIVE disent Hors ligne."""
    from unittest.mock import patch

    from gaia_opal_v93 import GaiaOpalWindow

    def _refused(*_a, **_k):
        raise ConnectionRefusedError(111, "Connection refused")

    with patch("core.live_status._urlopen_json", side_effect=_refused):
        win = GaiaOpalWindow()
        _APP.processEvents()
        win.refresh_live_status()
        _APP.processEvents()
    _icon, state = win._live_rows["Ollama"]
    assert state.text() == "Hors ligne"
    assert win.chat_page.model_combo.currentText() == "Ollama hors ligne"
    chat_txt = win.chat_page.status_label.text().lower()
    assert "caractères" not in chat_txt
    assert "injoignable" in chat_txt or "hors ligne" in chat_txt
    assert "En ligne" not in win.accueil_page.ollama_header.text()
    assert "Hors ligne" in win.config_page.ollama_settings_status.text()
    win._live_timer.stop()
    win.config_page.refresh_timer.stop()
    win.close()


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
