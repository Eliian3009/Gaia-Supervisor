"""Tests de couverture try/except — vérifie la robustesse de la gestion d'erreur."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bootstrap
from ui.status_collectors import (
    collect_resources,
    format_nodes,
    format_devices,
    format_network,
    format_usb,
    format_mail,
    fetch_monitoring,
    socket_ok,
    safe_call,
    _rust_network_line,
    _rust_system_metrics,
)


class TestSafeCall:
    """Vérifie que safe_call gère les erreurs correctement."""

    def test_safe_call_success(self):
        """safe_call renvoie le résultat de la fonction."""
        assert safe_call(lambda: 42) == 42

    def test_safe_call_exception(self):
        """safe_call renvoie le default en cas d'exception."""
        assert safe_call(lambda: 1/0, "default") == "default"

    def test_safe_call_none_default(self):
        """safe_call renvoie None par défaut."""
        assert safe_call(lambda: 1/0) is None


class TestCollectResources:
    """Vérifie que collect_resources ne plante jamais."""

    def test_collect_resources_returns_dict(self):
        """collect_resources renvoie toujours un dict."""
        result = collect_resources()
        assert isinstance(result, dict)

    def test_collect_resources_has_required_keys(self):
        """collect_resources a les clés requises."""
        result = collect_resources()
        assert "cpu" in result
        assert "ram" in result
        assert "gpu" in result
        assert "disk_text" in result

    def test_collect_resources_no_exception(self):
        """collect_resources ne lève jamais d'exception."""
        try:
            collect_resources()
        except Exception as exc:
            pytest.fail(f"collect_resources a levé: {exc}")


class TestFormatNodes:
    """Vérifie que format_nodes ne plante jamais."""

    def test_format_nodes_returns_str(self):
        """format_nodes renvoie toujours une str."""
        result = format_nodes(lambda ip, t: False, lambda h, p: False)
        assert isinstance(result, str)

    def test_format_nodes_no_exception(self):
        """format_nodes ne lève jamais d'exception."""
        try:
            format_nodes(lambda ip, t: False, lambda h, p: False)
        except Exception as exc:
            pytest.fail(f"format_nodes a levé: {exc}")


class TestFormatDevices:
    """Vérifie que format_devices ne plante jamais."""

    def test_format_devices_returns_str(self):
        """format_devices renvoie toujours une str."""
        result = format_devices()
        assert isinstance(result, str)

    def test_format_devices_no_exception(self):
        """format_devices ne lève jamais d'exception."""
        try:
            format_devices()
        except Exception as exc:
            pytest.fail(f"format_devices a levé: {exc}")


class TestFormatNetwork:
    """Vérifie que format_network ne plante jamais."""

    def test_format_network_returns_str(self):
        """format_network renvoie toujours une str."""
        result = format_network()
        assert isinstance(result, str)

    def test_format_network_no_exception(self):
        """format_network ne lève jamais d'exception."""
        try:
            format_network()
        except Exception as exc:
            pytest.fail(f"format_network a levé: {exc}")

    def test_rust_helpers_noop_in_test_mode(self, monkeypatch):
        """Sous GAIA_TEST_MODE le pont natif ne charge rien."""
        monkeypatch.setenv("GAIA_TEST_MODE", "1")
        assert _rust_network_line() is None
        assert _rust_system_metrics() is None


class TestFormatUsb:
    """Vérifie que format_usb ne plante jamais."""

    def test_format_usb_returns_str(self):
        """format_usb renvoie toujours une str."""
        result = format_usb()
        assert isinstance(result, str)

    def test_format_usb_no_exception(self):
        """format_usb ne lève jamais d'exception."""
        try:
            format_usb()
        except Exception as exc:
            pytest.fail(f"format_usb a levé: {exc}")


class TestFormatMail:
    """Vérifie que format_mail ne plante jamais."""

    def test_format_mail_returns_str(self):
        """format_mail renvoie toujours une str."""
        result = format_mail()
        assert isinstance(result, str)

    def test_format_mail_no_exception(self):
        """format_mail ne lève jamais d'exception."""
        try:
            format_mail()
        except Exception as exc:
            pytest.fail(f"format_mail a levé: {exc}")


class TestFetchMonitoring:
    """Vérifie que fetch_monitoring ne plante jamais."""

    def test_fetch_monitoring_returns_dict(self):
        """fetch_monitoring renvoie toujours un dict."""
        result = fetch_monitoring("127.0.0.1", 9999)
        assert isinstance(result, dict)

    def test_fetch_monitoring_no_exception(self):
        """fetch_monitoring ne lève jamais d'exception."""
        try:
            fetch_monitoring("127.0.0.1", 9999)
        except Exception as exc:
            pytest.fail(f"fetch_monitoring a levé: {exc}")


class TestSocketOk:
    """Vérifie que socket_ok ne plante jamais."""

    def test_socket_ok_returns_bool(self):
        """socket_ok renvoie toujours un bool."""
        result = socket_ok("127.0.0.1", 9999, 0.1)
        assert isinstance(result, bool)

    def test_socket_ok_no_exception(self):
        """socket_ok ne lève jamais d'exception."""
        try:
            socket_ok("127.0.0.1", 9999, 0.1)
        except Exception as exc:
            pytest.fail(f"socket_ok a levé: {exc}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
