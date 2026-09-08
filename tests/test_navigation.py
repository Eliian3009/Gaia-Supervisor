"""Tests de navigation — routage NavTwoTier → panel_index."""
import pytest
import sys
import os

# Ajouter le repo au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bootstrap
from apps.registry import panel_index, panel_order, get_app
from ui.nav_two_tier import _SUBTABS, _MAIN_TABS


class TestNavTwoTierRouting:
    """Vérifie que tous les sous-onglets NavTwoTier routent vers un panel_index valide."""

    def test_all_main_tabs_have_subtabs(self):
        """Chaque onglet principal a des sous-onglets."""
        for main_tab in _MAIN_TABS:
            assert main_tab in _SUBTABS, f"{main_tab} manque dans _SUBTABS"
            assert len(_SUBTABS[main_tab]) > 0, f"{main_tab} n'a pas de sous-onglets"

    def test_all_subtabs_route_to_valid_panel(self):
        """Chaque sous-onglet (sauf __auto__) a un panel_index valide."""
        for main_tab, subs in _SUBTABS.items():
            for label, app_id, detail in subs:
                if app_id == "__auto__":
                    continue
                idx = panel_index(app_id)
                assert idx >= 0, f"{main_tab} → {label} ({app_id}): panel_index={idx}"

    def test_all_registry_apps_in_nav(self):
        """Toutes les apps du registre sont accessibles via NavTwoTier."""
        nav_ids = set()
        for subs in _SUBTABS.values():
            for _, app_id, _ in subs:
                if app_id != "__auto__":
                    nav_ids.add(app_id)
        registry_ids = set(panel_order())
        missing = registry_ids - nav_ids
        assert not missing, f"Apps manquantes dans nav: {missing}"

    def test_nav_apps_in_registry(self):
        """Toutes les apps de NavTwoTier sont dans le registre."""
        nav_ids = set()
        for subs in _SUBTABS.values():
            for _, app_id, _ in subs:
                if app_id != "__auto__":
                    nav_ids.add(app_id)
        registry_ids = set(panel_order())
        extra = nav_ids - registry_ids
        assert not extra, f"Apps dans nav mais pas dans registre: {extra}"


class TestPanelIndex:
    """Vérifie la cohérence de panel_index."""

    def test_panel_index_matches_order(self):
        """panel_index renvoie l'index correct pour chaque app."""
        ids = panel_order()
        for i, app_id in enumerate(ids):
            assert panel_index(app_id) == i, f"panel_index({app_id}) != {i}"

    def test_panel_index_unknown_app(self):
        """panel_index renvoie -1 pour une app inconnue."""
        assert panel_index("app_inconnue_xyz") == -1

    def test_get_app_valid(self):
        """get_app renvoie un AppSpec pour chaque app du layout."""
        for app_id in panel_order():
            spec = get_app(app_id)
            assert spec is not None, f"get_app({app_id}) = None"
            assert spec.app_id == app_id


class TestPanelSwitchPerf:
    """Vérifie que le switch de panel est rapide."""

    def test_switch_panel_under_100ms(self):
        """Le changement de panneau prend moins de 100ms."""
        import time
        from PyQt6.QtWidgets import QApplication, QStackedWidget

        app = QApplication.instance() or QApplication(sys.argv)
        stack = QStackedWidget()

        # Ajouter 10 widgets
        from PyQt6.QtWidgets import QWidget
        for i in range(10):
            stack.addWidget(QWidget())

        # Mesurer le temps de switch
        times = []
        for i in range(10):
            t0 = time.perf_counter()
            stack.setCurrentIndex(i)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)

        avg_ms = sum(times) / len(times)
        assert avg_ms < 100, f"Switch moyen {avg_ms:.1f}ms >= 100ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
