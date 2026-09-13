"""Tests fumée des panneaux apps — nécessite PyQt6.

Sur CI Linux sans PyQt6 : ignorés automatiquement.
Pour forcer le skip : GAIA_SKIP_GUI_TESTS=1
"""
from __future__ import annotations

import os
import sys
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
    from PyQt6.QtWidgets import QApplication

_SKIP_REASON = (
    "PyQt6 requis pour test_apps_smoke "
    "(installer PyQt6 ou définir GAIA_SKIP_GUI_TESTS=1)"
)
skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, _SKIP_REASON)

_QT_APP = None


def _app():
    global _QT_APP
    _QT_APP = QApplication.instance() or _QT_APP or QApplication([])
    return _QT_APP


@skip_gui
@pytest.mark.gui
def test_apps_registry_lists_expected_apps():
    """Ordre + ids = registre statique `_APPS`, pas le layout persisté Windows."""
    import apps.registry as registry

    previous = list(registry._panel_order)
    try:
        # GaiaOpalWindow._load_layout_state() (test_apps_action_matrix, etc.)
        # pose un panel_order machine : creation_hub avant chat.
        registry.set_panel_order([])
        listed = registry.list_apps()
        app_ids = [app.app_id for app in listed]
        canonical = [spec.app_id for spec in registry._APPS]
        assert len(listed) == registry.APP_COUNT
        assert len(canonical) == registry.APP_COUNT
        assert app_ids == canonical
        assert len(set(app_ids)) == len(app_ids)
        for required in (
            "cube", "gaia_hub", "chat", "creation_hub", "voice",
            "knowledge", "home", "fleet", "plugins", "system",
        ):
            assert required in app_ids
    finally:
        registry.set_panel_order(previous)


@skip_gui
@pytest.mark.gui
def test_build_reconstructed_panels_under_qapplication():
    _app()
    from apps.registry import build_panel

    panel_ids = [
        "autopilot",
        "skills",
        "codegraph",
        "deploy",
        "sense",
        "world",
        "fleet",
        "files",
        "knowledge",
        "terminal",
        "agenda",
        "network",
        "mail",
        "studio3d",
        "unreal",
        "dreams",
        "imagegen",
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


@skip_gui
@pytest.mark.gui
def test_network_panel_smoke_contract():
    _app()
    from apps.network.panel import NetworkPanel

    panel = NetworkPanel()
    try:
        assert hasattr(panel, "wifi_list")
        assert hasattr(panel, "bt_list")
        assert hasattr(panel, "net_health_status")
        assert callable(panel._wifi_scan)
        assert callable(panel._refresh_network_health)
    finally:
        panel.deleteLater()


if __name__ == "__main__":
    if not _PYQT6_OK:
        print(f"SKIP: {_SKIP_REASON}", file=sys.stderr)
        sys.exit(0)
    raise SystemExit(unittest.main())
