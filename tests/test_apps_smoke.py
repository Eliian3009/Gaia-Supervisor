import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication


_QT_APP = None


def _app():
    global _QT_APP
    _QT_APP = QApplication.instance() or _QT_APP or QApplication([])
    return _QT_APP


def test_apps_registry_lists_expected_apps():
    import apps.registry as registry

    apps = registry.list_apps()
    app_ids = [app.app_id for app in apps]
    assert len(apps) >= 12
    assert app_ids[:6] == ["cube", "chat", "files", "terminal", "agenda", "network"]
    assert "home" in app_ids


def test_build_reconstructed_panels_under_qapplication():
    _app()
    from apps.registry import build_panel

    panel_ids = [
        "files",
        "terminal",
        "agenda",
        "network",
        "mail",
        "studio3d",
        "dreams",
        "health",
        "github",
        "vision",
        "voice",
        "home",
    ]
    panels = [build_panel(app_id) for app_id in panel_ids]
    try:
        assert all(panel is not None for panel in panels)
    finally:
        for panel in panels:
            panel.deleteLater()


def test_network_panel_smoke_contract():
    _app()
    from apps.network.panel import NetworkPanel

    panel = NetworkPanel()
    try:
        assert hasattr(panel, "wifi_list")
        assert hasattr(panel, "bt_list")
        assert callable(panel._wifi_scan)
    finally:
        panel.deleteLater()

