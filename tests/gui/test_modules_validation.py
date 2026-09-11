"""Validation complète des modules — UI + outils smoke."""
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
    from PyQt6.QtWidgets import QApplication

_SKIP_REASON = "PyQt6 requis (GAIA_SKIP_GUI_TESTS=1 pour ignorer)"
skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, _SKIP_REASON)

_QT_APP = None


def _app():
    global _QT_APP
    _QT_APP = QApplication.instance() or _QT_APP or QApplication([])
    return _QT_APP


def _build_panel(app_id: str):
    if app_id == "cube":
        from ui.gaia_minimal import GaiaMinimalShell

        return GaiaMinimalShell()
    if app_id == "chat":
        from gaia_chat import GaiaChatPanel

        return GaiaChatPanel()
    from apps.registry import build_panel

    return build_panel(app_id)


@skip_gui
@pytest.mark.gui
def test_all_modules_construct():
    _app()
    from apps.registry import APP_COUNT
    from core.module_validation import MODULE_CONTRACTS

    assert len(MODULE_CONTRACTS) == APP_COUNT
    for contract in MODULE_CONTRACTS:
        panel = _build_panel(contract.app_id)
        try:
            assert panel is not None, contract.app_id
        finally:
            if hasattr(panel, "stop"):
                panel.stop()
            panel.deleteLater()


@skip_gui
@pytest.mark.gui
def test_module_ui_contracts():
    _app()
    from core.module_validation import MODULE_CONTRACTS

    missing: list[str] = []
    for contract in MODULE_CONTRACTS:
        if not contract.required_attrs:
            continue
        panel = _build_panel(contract.app_id)
        try:
            for attr in contract.required_attrs:
                if not hasattr(panel, attr):
                    missing.append(f"{contract.app_id}.{attr}")
        finally:
            if hasattr(panel, "stop"):
                panel.stop()
            panel.deleteLater()
    assert not missing, f"Attributs manquants: {missing}"


@skip_gui
@pytest.mark.gui
def test_module_callable_contracts():
    _app()
    from core.module_validation import MODULE_CONTRACTS

    for contract in MODULE_CONTRACTS:
        if not contract.callable_attrs:
            continue
        panel = _build_panel(contract.app_id)
        try:
            for attr in contract.callable_attrs:
                assert hasattr(panel, attr), f"{contract.app_id}.{attr}"
                assert callable(getattr(panel, attr)), f"{contract.app_id}.{attr} not callable"
        finally:
            if hasattr(panel, "stop"):
                panel.stop()
            panel.deleteLater()


@pytest.mark.gui
def test_tool_smoke_contracts():
    """Smoke des outils documentés (hors PyQt6)."""
    import os
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    os.environ.setdefault("GAIA_BASE", str(root))
    os.environ.setdefault("GAIA_SIM", "1")

    from apps.base import _FALLBACKS
    from core.module_validation import MODULE_CONTRACTS

    try:
        from kernel.tool import get_tool_registry
    except Exception:
        return

    reg = get_tool_registry()
    missing: list[str] = []
    for contract in MODULE_CONTRACTS:
        for tool in contract.smoke_tools:
            if reg.get(tool) is None and tool not in _FALLBACKS:
                missing.append(f"{contract.app_id}:{tool}")
    assert not missing, f"Outils manquants: {missing}"


@skip_gui
@pytest.mark.gui
def test_expert_window_switches_all_modules():
    _app()
    from core.ui_mode import MODE_EXPERT, set_ui_mode
    from gaia_opal import GaiaOpalWindow
    from apps.registry import list_apps

    set_ui_mode(MODE_EXPERT)
    win = GaiaOpalWindow(_app())
    win.resize(1200, 720)
    win.show()
    _app().processEvents()
    try:
        for spec in list_apps():
            if spec.app_id == "cube":
                continue
            win.switch_app_by_id(spec.app_id)
            _app().processEvents()
            idx = win.panels.currentIndex()
            assert idx >= 0, spec.app_id
    finally:
        if hasattr(win, "expert_shell"):
            win.expert_shell.stop_timers()
        if hasattr(win, "status_column"):
            win.status_column.stop_timers()
        win.close()
        win.deleteLater()
        _app().processEvents()


if __name__ == "__main__":
    raise SystemExit(unittest.main())
