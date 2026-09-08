"""Tests d'intégration — vérifie que tous les modules fonctionnent ensemble."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bootstrap


class TestIntegration:
    """Tests d'intégration pour vérifier la cohérence globale."""

    def test_all_ui_modules_importable(self):
        """Tous les modules UI sont importables."""
        modules = [
            "ui.status_column",
            "ui.themes",
            "ui.card_styles",
            "ui.theme",
            "ui.media_bar",
            "ui.frigate_dashboard",
            "ui.insight_rail",
            "ui.expert_sidebar",
            "ui.novice_home",
            "ui.gaia_minimal",
            "ui.live_creations",
            "ui.novice_header",
            "ui.novice_chat_column",
            "ui.expert_navigation",
            "ui.metric_row",
            "ui.model_status_row",
            "ui.hardware_metrics",
            "ui.mode_switch",
            "ui.toggle_switch",
            "ui.chat_bubble",
            "ui.minimal_bubble",
            "ui.nav_module_button",
            "ui.nav_quick_button",
            "ui.nav_group_card",
            "ui.camera_preview",
            "ui.mic_level_widget",
            "ui.frigate_api",
            "ui.heatmap_widget",
            "ui.last_detection_badge",
            "ui.minimal_qss_shell",
            "ui.minimal_qss_global",
            "ui.accessibility_qss",
            "ui.creation_viewer",
            "ui.color_constants",
            "ui.wasteland_config",
            "ui.card_qss",
            "ui.theme_definitions",
            "ui.theme_engine",
            "ui.status_collectors",
        ]
        for mod in modules:
            try:
                __import__(mod)
            except ImportError as exc:
                pytest.fail(f"Impossible d'importer {mod}: {exc}")

    def test_all_apps_registry_importable(self):
        """Toutes les apps du registre sont importables."""
        from apps.registry import panel_order, build_panel
        for app_id in panel_order():
            try:
                spec = build_panel(app_id)
                assert spec is not None
            except Exception as exc:
                pytest.fail(f"build_panel({app_id}) a échoué: {exc}")

    def test_theme_system_coherence(self):
        """Le système de thèmes est cohérent."""
        from ui.themes import THEMES, THEME_NAMES, THEME_DEFAULT, get_t, set_theme
        from ui.theme import THEME, sync

        # Vérifier que tous les thèmes ont les clés requises
        for name, theme in THEMES.items():
            for key in ["bg", "panel", "line", "accent", "ink"]:
                assert key in theme, f"Thème {name} manque la clé {key}"

        # Vérifier que le thème par défaut est valide
        assert THEME_DEFAULT in THEMES

        # Vérifier que get_t renvoie le thème actif
        t = get_t()
        assert t is not None
        assert "bg" in t

    def test_navigation_completeness(self):
        """La navigation couvre toutes les apps."""
        from apps.registry import panel_order
        from ui.nav_two_tier import _SUBTABS

        nav_ids = set()
        for subs in _SUBTABS.values():
            for _, app_id, _ in subs:
                if app_id != "__auto__":
                    nav_ids.add(app_id)

        registry_ids = set(panel_order())
        assert nav_ids == registry_ids, f"Nav: {nav_ids}, Registry: {registry_ids}"

    def test_status_collectors_robustness(self):
        """Les collecteurs ne plantent jamais."""
        from ui.status_collectors import (
            collect_resources,
            format_nodes,
            format_devices,
            format_network,
            format_usb,
            format_mail,
            fetch_monitoring,
            socket_ok,
        )

        # Aucune de ces fonctions ne doit lever d'exception
        collect_resources()
        format_nodes(lambda ip, t: False, lambda h, p: False)
        format_devices()
        format_network()
        format_usb()
        format_mail()
        fetch_monitoring("127.0.0.1", 9999)
        socket_ok("127.0.0.1", 9999, 0.1)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
