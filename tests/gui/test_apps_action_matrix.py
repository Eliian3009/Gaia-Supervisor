"""Matrice 34 apps × actions principales — contrats UI + chrome chat."""
from __future__ import annotations

import os
import unittest
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_SIM", "1")

_SKIP = os.environ.get("GAIA_SKIP_GUI_TESTS") == "1"

try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, "PyQt6 requis")


# Actions principales par app (boutons / méthodes documentées)
APP_PRIMARY_ACTIONS: dict[str, tuple[str, ...]] = {
    "cube": ("set_shell_chrome_visible",),
    "gaia_hub": ("refresh",),
    "chat": ("set_toolbar_visible", "_send_message"),
    "files": ("_query", "_index"),
    "knowledge": ("_on_search", "_on_index"),
    "deploy": ("_list", "_status", "_enqueue_deploy"),
    "fleet": ("_enqueue", "refresh"),
    "codegraph": ("_build", "_impact", "_ctx"),
    "mail": ("refresh",),
    "agenda": ("refresh",),
    "network": ("_wifi_scan",),
    "health": ("refresh",),
    "autopilot": ("refresh",),
    "settings": ("refresh",),
    "notes": ("refresh",),
    "contacts": ("refresh",),
    "terminal": ("_run",),
    "vision": ("refresh",),
    "voice": ("refresh",),
    "home": ("refresh",),
    "github": ("_search",),
    "dreams": ("refresh",),
    "studio3d": ("refresh",),
    "imagegen": ("refresh",),
    "system": ("refresh",),
    "unreal": ("refresh",),
    "plugins": ("refresh",),
    "skills": ("refresh",),
    "creation_hub": ("_save_prefs",),
    "connection_hub": ("_usb_scan",),
    "sense": ("_presence",),
    "world": ("_brief",),
    "pentest_hub": ("refresh",),
    "rag": ("_search",),
}


def _build_panel(app_id: str):
    if app_id == "cube":
        from ui_cube import CubeHome

        return CubeHome()
    if app_id == "chat":
        from gaia_chat import GaiaChatPanel

        return GaiaChatPanel()
    from apps.registry import build_panel

    return build_panel(app_id)


@skip_gui
class TestAppsActionMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PyQt6.QtWidgets import QApplication

        cls._app = QApplication.instance() or QApplication([])

    @pytest.mark.gui
    def test_thirty_four_apps_registered(self):
        from apps.registry import APP_COUNT, list_apps

        specs = list_apps()
        self.assertEqual(APP_COUNT, 34)
        self.assertEqual(len(specs), 34)

    @pytest.mark.gui
    def test_primary_actions_callable(self):
        from apps.registry import list_apps

        missing: list[str] = []
        for spec in list_apps():
            actions = APP_PRIMARY_ACTIONS.get(spec.app_id, ("refresh",))
            panel = _build_panel(spec.app_id)
            try:
                for action in actions:
                    if not hasattr(panel, action):
                        missing.append(f"{spec.app_id}.{action}")
                    elif not callable(getattr(panel, action)):
                        missing.append(f"{spec.app_id}.{action}:not_callable")
            finally:
                if hasattr(panel, "stop"):
                    panel.stop()
                panel.deleteLater()
        self.assertEqual(missing, [], f"Actions manquantes: {missing}")

    @pytest.mark.gui
    def test_chat_chrome_no_double_shell(self):
        from core.ui_mode import MODE_EXPERT, set_ui_mode
        from gaia_opal import GaiaOpalWindow
        from ui.pill_metrics import CHAT_STAGE_APPS

        set_ui_mode(MODE_EXPERT)
        win = GaiaOpalWindow(self._app)
        win.show()
        self._app.processEvents()
        try:
            for app_id in CHAT_STAGE_APPS:
                if app_id == "cube":
                    continue
                win.switch_app_by_id(app_id)
                self._app.processEvents()
                self.assertFalse(win.expert_shell._chrome.isVisible(), app_id)
        finally:
            win.close()


if __name__ == "__main__":
    unittest.main()
