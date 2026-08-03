"""Affichage humain du panneau Réseau (pas de JSON brut dans les libellés)."""
import os
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["GAIA_BASE"] = tempfile.mkdtemp(prefix="gaia-net-ui-")
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"
os.environ["GAIA_SIM"] = "1"

from PyQt6.QtWidgets import QApplication

_QT_APP = None


def _app():
    global _QT_APP
    _QT_APP = QApplication.instance() or _QT_APP or QApplication([])
    return _QT_APP


def test_network_panel_shows_human_status_and_enriched_rows():
    _app()
    from apps.network.panel import NetworkPanel
    from core.confirm_tokens import issue_token

    panel = NetworkPanel()
    try:
        panel.refresh()
        wifi_txt = panel.wifi_status.text()
        bt_txt = panel.bt_status.text()
        assert "{" not in wifi_txt and "ok" not in wifi_txt.lower()
        assert "{" not in bt_txt
        assert "Wi-Fi" in wifi_txt or "connecte" in wifi_txt.lower() or "Non connecte" in wifi_txt
        assert "Bluetooth" in bt_txt

        assert panel.wifi_list.count() >= 1
        assert panel.bt_list.count() >= 1

        # Lignes BT enrichies : adresse + etat
        verret_row = None
        for i in range(panel.bt_list.count()):
            item = panel.bt_list.item(i)
            if "Verret-TV-65" in item.text():
                verret_row = item
                break
        assert verret_row is not None
        assert "65:65:00:AA:BB:CC" in verret_row.text()
        assert "visible" in verret_row.text() or "appaire" in verret_row.text()

        # Connexion Wi-Fi Verret → statut lisible + marqueur ●
        tok = issue_token("wifi_force", "Verret")
        res = panel._call(
            "network", "wifi_connect", ssid="Verret", password="x", force=True, confirm_token=tok
        )
        assert res.get("ok")
        panel._wifi_status()
        panel._relabel_wifi_list()
        assert "Verret" in panel.wifi_status.text()
        assert "{" not in panel.wifi_status.text()
        marked = False
        for i in range(panel.wifi_list.count()):
            if panel.wifi_list.item(i).text().startswith("● Verret"):
                marked = True
                break
        assert marked, "SSID connecte doit etre marque dans la liste"

        # BT pair+connect → ligne passe a connecte
        addr = "65:65:00:AA:BB:CC"
        panel._call("bt", "bt_pair", address=addr, force=True, confirm_token=issue_token("bt_force", addr))
        panel._call("bt", "bt_connect", address=addr, force=True, confirm_token=issue_token("bt_force", addr))
        panel._refresh_bt_rows_from_scan()
        for i in range(panel.bt_list.count()):
            item = panel.bt_list.item(i)
            data = item.data(32)
            if isinstance(data, dict) and data.get("addr", "").upper() == addr.upper():
                assert "connecte" in item.text()
                assert data.get("connected") is True
                break
        else:
            raise AssertionError("Verret-TV-65 absent apres refresh")

        summary = panel.format_user_result(
            {"ok": True, "device": {"name": "Verret-TV-65", "paired": True, "connected": True}}
        )
        assert "Verret-TV-65" in summary
        assert "connecte" in summary
        assert "{" not in summary
    finally:
        panel.deleteLater()


def test_format_user_result_trust0_codes():
    _app()
    from apps.base import BaseAppPanel

    class _P(BaseAppPanel):
        pass

    p = _P()
    try:
        msg = p.format_user_result(
            {"ok": False, "code": "needs_confirm_token", "error": "jeton manquant"}
        )
        assert "Trust=0" in msg
        assert "{" not in msg
    finally:
        p.deleteLater()
