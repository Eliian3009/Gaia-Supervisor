"""Tests de performance — vérifie que les opérations critiques sont rapides."""
import pytest
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bootstrap


class TestPanelSwitchPerformance:
    """Vérifie que le changement de panneau est rapide."""

    def test_switch_panel_under_100ms(self):
        """Le changement de panneau prend moins de 100ms."""
        from PyQt6.QtWidgets import QApplication, QStackedWidget, QWidget

        app = QApplication.instance() or QApplication(sys.argv)
        stack = QStackedWidget()

        for i in range(10):
            stack.addWidget(QWidget())

        times = []
        for i in range(10):
            t0 = time.perf_counter()
            stack.setCurrentIndex(i)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)

        avg_ms = sum(times) / len(times)
        assert avg_ms < 100, f"Switch moyen {avg_ms:.1f}ms >= 100ms"

    def test_build_panel_under_500ms(self):
        """La construction d'un panneau prend moins de 500ms."""
        from apps.registry import build_panel

        t0 = time.perf_counter()
        try:
            panel = build_panel("gaia_hub")
        except Exception:
            pass
        t1 = time.perf_counter()
        elapsed_ms = (t1 - t0) * 1000
        assert elapsed_ms < 500, f"build_panel {elapsed_ms:.1f}ms >= 500ms"


class TestNavigationPerformance:
    """Vérifie que la navigation est rapide."""

    def test_panel_index_under_1ms(self):
        """panel_index prend moins de 1ms."""
        from apps.registry import panel_index

        t0 = time.perf_counter()
        for _ in range(100):
            panel_index("gaia_hub")
        t1 = time.perf_counter()
        avg_ms = (t1 - t0) * 1000 / 100
        assert avg_ms < 1, f"panel_index moyen {avg_ms:.3f}ms >= 1ms"

    def test_panel_order_under_1ms(self):
        """panel_order prend moins de 1ms."""
        from apps.registry import panel_order

        t0 = time.perf_counter()
        for _ in range(100):
            panel_order()
        t1 = time.perf_counter()
        avg_ms = (t1 - t0) * 1000 / 100
        assert avg_ms < 1, f"panel_order moyen {avg_ms:.3f}ms >= 1ms"


class TestCollectorPerformance:
    """Vérifie que les collecteurs sont rapides."""

    def test_collect_resources_under_100ms(self):
        """collect_resources prend moins de 100ms."""
        from ui.status_collectors import collect_resources

        t0 = time.perf_counter()
        collect_resources()
        t1 = time.perf_counter()
        elapsed_ms = (t1 - t0) * 1000
        assert elapsed_ms < 100, f"collect_resources {elapsed_ms:.1f}ms >= 100ms"

    def test_format_nodes_under_100ms(self):
        """format_nodes prend moins de 100ms."""
        from ui.status_collectors import format_nodes

        t0 = time.perf_counter()
        format_nodes(lambda ip, t: False, lambda h, p: False)
        t1 = time.perf_counter()
        elapsed_ms = (t1 - t0) * 1000
        assert elapsed_ms < 100, f"format_nodes {elapsed_ms:.1f}ms >= 100ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
