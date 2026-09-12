"""Sondes d'état unifiées — une vérité pour ÉTAT LIVE, Chat et Providers."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("GAIA_TEST_MODE", "1")
os.environ.setdefault("GAIA_SIM", "1")

import bootstrap  # noqa: F401

from core.live_status import (
    format_probe_error,
    live_services,
    probe_ollama,
    scan_status_text,
    service_label,
)


def test_format_probe_error_strips_http_pool_dump():
    raw = (
        "HTTPConnectionPool(host='127.0.0.1', port=11434): Max retries exceeded "
        "with url: /api/tags (Caused by NewConnectionError('<urllib3.connection."
        "HTTPConnection object at 0x7f>: Failed to establish a new connection: "
        "[Errno 111] Connection refused'))"
    )
    text = format_probe_error(raw)
    assert "caractères" not in text
    assert "HTTPConnectionPool" not in text
    assert "Caused by" not in text
    assert "11434" in text or "Ollama" in text or "joignable" in text.lower()
    assert len(text) <= 180


def test_format_probe_error_does_not_fuse_char_counter():
    text = format_probe_error(ConnectionError("boom"))
    assert not text.endswith("caractères")
    assert " 0 " not in text


def test_scan_status_never_mixes_running_and_result():
    running = scan_status_text(scanning=True, count=1, error=None, kind="réseau(x)")
    done = scan_status_text(scanning=False, count=1, error=None, kind="réseau(x)")
    empty = scan_status_text(scanning=False, count=0, error=None, kind="réseau(x)")
    failed = scan_status_text(scanning=False, count=None, error="timeout", kind="réseau(x)")
    assert "en cours" in running.lower()
    assert "1" in done and "en cours" not in done.lower()
    assert "aucun" in empty.lower()
    assert "timeout" in failed
    assert running != done


def test_service_label_is_binary():
    assert service_label(True) == "En ligne"
    assert service_label(False) == "Hors ligne"


def test_probe_ollama_uses_api_tags_not_hardcoded_online():
    class _Resp:
        def read(self):
            return b'{"models":[{"name":"qwen3:4b","size":2500000000}]}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    with patch("urllib.request.urlopen", return_value=_Resp()):
        snap = probe_ollama(timeout=0.2)
    assert snap["ok"] is True
    assert snap["label"] == "En ligne"
    assert snap["models"][0]["name"] == "qwen3:4b"


def test_probe_ollama_offline_when_tags_fails():
    def _boom(*_a, **_k):
        raise OSError("Connection refused")

    with patch("urllib.request.urlopen", side_effect=_boom):
        snap = probe_ollama(timeout=0.2)
    assert snap["ok"] is False
    assert snap["label"] == "Hors ligne"
    assert snap["models"] == []
    assert snap["error"]
    assert "caractères" not in snap["error"]


def test_live_services_share_ollama_probe():
    offline = {
        "ok": False,
        "name": "Ollama",
        "label": "Hors ligne",
        "models": [],
        "error": "Ollama injoignable (127.0.0.1:11434)",
        "host": "127.0.0.1",
        "port": 11434,
    }
    with patch("core.live_status.probe_ollama", return_value=offline):
        services = live_services()
    ollama = next(s for s in services if s["name"] == "Ollama")
    assert ollama["ok"] is False
    assert ollama["label"] == "Hors ligne"


def test_probe_ollama_connection_refused_never_online():
    """Terrain Eliian : Ollama arrêté (refus 127.0.0.1:11434) ≠ En ligne."""
    def _refused(*_a, **_k):
        raise ConnectionRefusedError(111, "Connection refused")

    with patch("urllib.request.urlopen", side_effect=_refused):
        snap = probe_ollama(timeout=0.2)
    assert snap["ok"] is False
    assert snap["label"] != "En ligne"
    assert snap["label"] == "Hors ligne"
    assert snap.get("fresh") is True


def test_probe_ollama_not_stale_after_previous_success():
    """Un succès précédent ne doit jamais rester collé (pas de cache)."""
    class _Ok:
        status = 200

        def read(self):
            return b'{"models":[{"name":"qwen3:4b"}]}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    with patch("urllib.request.urlopen", return_value=_Ok()):
        first = probe_ollama(timeout=0.2)
    assert first["ok"] is True
    with patch("urllib.request.urlopen", side_effect=ConnectionRefusedError("refused")):
        second = probe_ollama(timeout=0.2)
    assert second["ok"] is False
    assert second["label"] == "Hors ligne"
    assert second["models"] == []


def test_probe_ollama_hits_cfg_host_port():
    seen = []

    class _Ok:
        status = 200

        def read(self):
            return b'{"models":[]}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def _open(req, timeout=1):
        seen.append(getattr(req, "full_url", None) or str(req))
        return _Ok()

    with patch("core.live_status.gc.ollama_host_port", return_value=("10.0.0.1", 11434)):
        with patch("urllib.request.urlopen", side_effect=_open):
            snap = probe_ollama(timeout=0.2)
    assert snap["host"] == "10.0.0.1"
    assert snap["port"] == 11434
    assert any("10.0.0.1:11434/api/tags" in u for u in seen)


def test_probe_ollama_sends_no_cache_headers():
    headers_seen = []

    class _Ok:
        status = 200

        def read(self):
            return b'{"models":[]}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def _open(req, timeout=1):
        headers_seen.append({k.lower(): v for k, v in req.header_items()})
        return _Ok()

    with patch("urllib.request.urlopen", side_effect=_open):
        snap = probe_ollama(timeout=0.2)
    assert snap["fresh"] is True
    assert headers_seen
    merged = {k: v for h in headers_seen for k, v in h.items()}
    assert "no-cache" in merged.get("cache-control", "").lower()


def test_probe_ollama_real_socket_refused_is_offline():
    """Sans mock : si 127.0.0.1:11434 refuse, la sonde ne ment pas."""
    import socket

    import gaia_common as gc

    host, port = gc.ollama_host_port()
    reachable = False
    try:
        sock = socket.create_connection((host, port), timeout=0.25)
        sock.close()
        reachable = True
    except OSError:
        reachable = False
    snap = probe_ollama(timeout=0.3)
    assert snap["fresh"] is True
    assert snap["host"] == host
    assert snap["port"] == port
    if not reachable:
        assert snap["ok"] is False
        assert snap["label"] == "Hors ligne"
        assert snap["label"] != "En ligne"
