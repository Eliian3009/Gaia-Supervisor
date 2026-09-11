"""Smoke GUI : boutons sidebar v9.3 + tuiles Accueil → currentWidget."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("GAIA_TEST_MODE", "1")

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_SKIP = os.environ.get("GAIA_SKIP_GUI_TESTS") == "1"
try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

pytestmark = [
    pytest.mark.gui,
    pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis (ou GAIA_SKIP_GUI_TESTS=1)"),
]


@pytest.fixture
def app():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


@pytest.fixture
def win(app, monkeypatch):
    from gaia_opal import GaiaOpalWindow

    monkeypatch.setattr("gaia_opal.wifi_scan", lambda: [], raising=False)
    monkeypatch.setattr("gaia_opal.bluetooth_scan", lambda: [], raising=False)
    monkeypatch.setattr("gaia_opal.usb_scan", lambda: [], raising=False)
    window = GaiaOpalWindow(app, kernel_status={"kernel": "sim", "degraded": False})
    window.show()
    app.processEvents()
    yield window
    window.close()
    window.deleteLater()
    app.processEvents()


def _checked_labels(window) -> list[str]:
    return [btn.text().strip() for btn in window.nav_buttons if btn.isChecked()]


def test_window_title_is_product_console(win):
    from gaia_opal import PRODUCT_NAME, WINDOW_TITLE

    assert win.windowTitle() == WINDOW_TITLE
    assert PRODUCT_NAME == "Ga-iA-Opal-V0.1"
    assert "Ga-iA-Opal-V0.1" in win.windowTitle()
    assert "Console IA locale" in win.windowTitle()
    from PyQt6.QtWidgets import QLabel

    logo = win.findChild(QLabel, "sidebarLogo")
    title = win.findChild(QLabel, "sidebarTitle")
    assert logo is not None
    assert title is not None
    assert "Ga-iA-Opal-V0.1" in title.text()
    assert logo.pixmap() is not None and not logo.pixmap().isNull()


def test_sidebar_labels_match_page_by_label(win):
    from gaia_opal import SIDEBAR_LABELS

    assert list(SIDEBAR_LABELS) == [
        "Accueil",
        "Chat",
        "Réseau",
        "Création",
        "Vision",
        "DeepTutor",
        "Reconnaissance",
        "Providers",
        "Voix",
        "Configuration",
    ]
    labels = [btn.text().strip() for btn in win.nav_buttons]
    assert labels == list(SIDEBAR_LABELS)
    assert list(win.page_by_label) == list(SIDEBAR_LABELS)
    for label, page in win.page_by_label.items():
        assert win.center_stack.indexOf(page) >= 0, label


def test_sidebar_buttons_set_current_widget(win, app):
    from gaia_opal import SIDEBAR_LABELS

    for btn in win.nav_buttons:
        label = btn.text().strip()
        assert label in SIDEBAR_LABELS
        btn.click()
        app.processEvents()
        assert win.center_stack.currentWidget() is win.page_by_label[label], label
        assert _checked_labels(win) == [label], label


def test_accueil_tiles_set_current_widget_and_sidebar_check(win, app):
    tiles = getattr(win.accueil_page, "tiles", None)
    assert tiles, "AccueilPage.tiles manquant"
    expected = ("Chat", "Réseau", "Création", "Configuration")
    assert tuple(tiles) == expected

    win._on_nav("Accueil")
    app.processEvents()
    assert win.center_stack.currentWidget() is win.page_by_label["Accueil"]

    for label, tile in tiles.items():
        tile.mousePressEvent(None)
        app.processEvents()
        assert win.center_stack.currentWidget() is win.page_by_label[label], label
        assert _checked_labels(win) == [label], f"tuile {label} doit cocher le bouton sidebar"
