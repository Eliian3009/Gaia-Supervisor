"""Un seul item de navigation actif à la fois (sidebar / NavTwoTier)."""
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
    from PyQt6.QtWidgets import QApplication

    _APP = QApplication.instance() or QApplication([])

pytestmark = pytest.mark.gui


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_nav_two_tier_single_sub_active():
    from ui.nav_two_tier import NavTwoTier

    nav = NavTwoTier(initial_main="Accueil")
    _APP.processEvents()
    nav.set_active_app("chat")
    _APP.processEvents()
    checked = [b.text() for b in nav._sub_btns if b.isChecked()]
    assert checked == ["Chat"], checked
    nav.set_active_app("network")
    _APP.processEvents()
    main_checked = [n for n, b in nav._main_btns.items() if b.isChecked()]
    assert main_checked == ["Réseau"], main_checked
    sub_checked = [b.text() for b in nav._sub_btns if b.isChecked()]
    assert sub_checked == ["Réseau"], sub_checked


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_expert_shell_set_active_panel_syncs_nav():
    from core.ui_mode import MODE_EXPERT
    from ui.expert_shell import GaiaExpertShell
    from apps.registry import panel_index

    shell = GaiaExpertShell(MODE_EXPERT, "Orange Rouille", ping_fn=lambda *_a, **_k: False)
    _APP.processEvents()
    idx = panel_index("chat")
    shell.set_active_panel(idx)
    _APP.processEvents()
    checked = [b.text() for b in shell.nav_two_tier._sub_btns if b.isChecked()]
    assert len(checked) == 1
    assert checked[0] == "Chat"
    shell.stop_timers()


@pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis")
def test_v93_nav_one_active_and_correct_page():
    """Console V0.1 : DeepTutor ne reste pas coché quand on ouvre Chat."""
    from gaia_opal_v93 import GaiaOpalWindow

    win = GaiaOpalWindow()
    _APP.processEvents()
    win._on_nav("DeepTutor")
    _APP.processEvents()
    win._on_nav("Chat")
    _APP.processEvents()
    active = [b.nav_id for b in win.nav_buttons if b.isChecked()]
    assert active == ["Chat"], active
    assert win.center_stack.currentWidget() is win.chat_page
    if hasattr(win, "_live_timer"):
        win._live_timer.stop()
    if hasattr(win, "config_page") and hasattr(win.config_page, "refresh_timer"):
        win.config_page.refresh_timer.stop()
    win.close()
