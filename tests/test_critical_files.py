"""Tests de couverture try/except — vérifie la robustesse des fichiers critiques."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bootstrap


class TestRegistryRobustness:
    """Vérifie que apps/registry.py ne plante jamais."""

    def test_panel_index_no_exception(self):
        """panel_index ne lève jamais d'exception."""
        from apps.registry import panel_index
        try:
            panel_index("app_inconnue")
            panel_index("")
            panel_index(None)
        except Exception as exc:
            pytest.fail(f"panel_index a levé: {exc}")

    def test_panel_order_no_exception(self):
        """panel_order ne lève jamais d'exception."""
        from apps.registry import panel_order
        try:
            panel_order()
        except Exception as exc:
            pytest.fail(f"panel_order a levé: {exc}")

    def test_get_app_no_exception(self):
        """get_app ne lève jamais d'exception."""
        from apps.registry import get_app
        try:
            get_app("app_inconnue")
            get_app("")
        except Exception as exc:
            pytest.fail(f"get_app a levé: {exc}")


class TestExpertShellRobustness:
    """Vérifie que ui/expert_shell.py ne plante jamais."""

    def test_set_active_panel_no_exception(self):
        """set_active_panel ne lève jamais d'exception."""
        from ui.expert_shell import GaiaExpertShell
        try:
            shell = GaiaExpertShell.__new__(GaiaExpertShell)
            shell.set_active_panel(-1)
            shell.set_active_panel(999)
        except Exception as exc:
            pytest.fail(f"set_active_panel a levé: {exc}")


class TestGaiaCommonRobustness:
    """Vérifie que core/gaia_common.py ne plante jamais."""

    def test_cfg_no_exception(self):
        """cfg ne lève jamais d'exception."""
        from core.gaia_common import cfg
        try:
            cfg("cle_inconnue", "default")
            cfg("")
        except Exception as exc:
            pytest.fail(f"cfg a levé: {exc}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
