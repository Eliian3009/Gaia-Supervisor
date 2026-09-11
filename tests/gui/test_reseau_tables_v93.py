"""Smoke GUI : NetworkTable interactive + boutons Réseau (console v9.3)."""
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
    pytest.mark.skipif(not _PYQT6_OK or _SKIP, reason="PyQt6 requis"),
]


@pytest.fixture
def app():
    from PyQt6.QtWidgets import QApplication

    return QApplication.instance() or QApplication([])


def test_network_table_payload_select_first_clear(app):
    from gaia_opal import NetworkTable

    table = NetworkTable(["SSID", "Signal"])
    table.add_row(["Box", "80%"], payload={"ssid": "Box", "source": "profile"})
    table.add_row(["Guest", "20%"], payload={"ssid": "Guest"})
    table.select_first()
    app.processEvents()
    payload = table.get_selected_payload()
    assert payload["ssid"] == "Box"
    table.clear_rows()
    assert table.rowCount() == 0
    assert table.get_selected_payload() is None


def test_reseau_action_buttons_follow_selection(app, monkeypatch):
    monkeypatch.setattr("gaia_opal.wifi_scan", lambda: [
        {"ssid": "Box_Maison", "signal": "80%", "auth": "WPA2", "channel": "6", "bssid": "aa"}
    ])
    monkeypatch.setattr("gaia_opal.bluetooth_scan", lambda: [])
    monkeypatch.setattr("gaia_opal.usb_scan", lambda: [
        {"name": "Hub USB", "status": "OK", "id": "USB\\VID_1"}
    ])

    from gaia_opal import ReseauPage

    page = ReseauPage(None)
    page._scanned = True
    page._scan_device("wifi")
    app.processEvents()
    assert page.wifi_table.rowCount() == 1
    for btn in page.wifi_action_btns:
        assert btn.isEnabled()
    page.wifi_table.clearSelection()
    app.processEvents()
    for btn in page.wifi_action_btns:
        assert not btn.isEnabled()
    assert page.wifi_location_btn is not None
    assert "localisation" in page.wifi_location_btn.text().lower()


def test_reseau_empty_reason_ux(app, monkeypatch):
    monkeypatch.setattr(
        "gaia_opal.wifi_scan",
        lambda: [{"_empty_reason": "location_blocked"}],
    )
    monkeypatch.setattr("gaia_opal.bluetooth_scan", lambda: [])
    monkeypatch.setattr("gaia_opal.usb_scan", lambda: [])

    from gaia_opal import ReseauPage

    page = ReseauPage(None)
    page._scanned = True
    page._scan_device("wifi")
    app.processEvents()
    assert page.wifi_table.rowCount() == 0
    shown = page.wifi_results.toPlainText().lower()
    assert "localisation" in shown or "autoriser" in shown or "aucun" in shown


def test_reseau_diag_uses_selected_payload(app, monkeypatch):
    monkeypatch.setattr("gaia_opal.wifi_scan", lambda: [
        {"ssid": "Fibre", "signal": "50%", "auth": "profil", "channel": "", "bssid": ""}
    ])
    monkeypatch.setattr("gaia_opal.bluetooth_scan", lambda: [])
    monkeypatch.setattr("gaia_opal.usb_scan", lambda: [])

    from gaia_opal import ReseauPage

    page = ReseauPage(None)
    page._scanned = True
    page._scan_device("wifi")
    app.processEvents()
    page.wifi_table.select_first()
    page._diag_selected("wifi")
    assert "Fibre" in page.wifi_results.toPlainText()
