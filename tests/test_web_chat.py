"""Surface 5 — web chat-first Trust=0, opt-in GAIA_ALLOW_WEB=1, bind loopback."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture
def web_env(monkeypatch):
    monkeypatch.setenv("GAIA_ALLOW_WEB", "1")
    monkeypatch.setenv("GAIA_TEST_MODE", "1")
    yield
    # recreate app after env changes in each test via importlib


def _client(monkeypatch, allow_web: str | None):
    if allow_web is None:
        monkeypatch.delenv("GAIA_ALLOW_WEB", raising=False)
    else:
        monkeypatch.setenv("GAIA_ALLOW_WEB", allow_web)
    import importlib
    import core.web_chat as wc
    importlib.reload(wc)
    from fastapi.testclient import TestClient
    return TestClient(wc.create_app()), wc


def test_web_refused_without_gaia_allow_web(monkeypatch):
    client, _wc = _client(monkeypatch, None)
    r = client.get("/health")
    assert r.status_code == 403
    body = r.json()
    assert body["ok"] is False
    assert "GAIA_ALLOW_WEB" in body["error"]


def test_health_and_chat_page_when_allowed(monkeypatch):
    client, wc = _client(monkeypatch, "1")
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    assert body["surface"] == "chat"
    assert body.get("trust") == 0

    page = client.get("/")
    assert page.status_code == 200
    assert "text/html" in page.headers.get("content-type", "")
    html = page.text
    assert "chat" in html.lower()
    assert "/api/chat" in html
    assert "34 apps" not in html.lower()


def test_bind_host_clamped_to_loopback():
    from core.web_chat import resolve_bind_host

    assert resolve_bind_host("0.0.0.0") == "127.0.0.1"
    assert resolve_bind_host("::") == "127.0.0.1"
    assert resolve_bind_host("10.0.0.1") == "127.0.0.1"
    assert resolve_bind_host("127.0.0.1") == "127.0.0.1"
    assert resolve_bind_host("localhost") == "127.0.0.1"


def test_os_py_web_launches_web_chat_not_supervisor_by_default():
    src = (ROOT / "os.py").read_text(encoding="utf-8")
    assert "core.web_chat:app" in src
    assert "GAIA_WEB_LEGACY" in src
    assert "GAIA_ALLOW_WEB" in src


def test_chat_post_empty_message(monkeypatch):
    client, _wc = _client(monkeypatch, "1")
    r = client.post("/api/chat", json={"message": ""})
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is False
    assert "message" in body["error"].lower()


def test_chat_post_uses_ollama_local_only(monkeypatch):
    client, wc = _client(monkeypatch, "1")

    def fake_ollama(messages, **kwargs):
        assert kwargs.get("fallback") is False
        return "bonjour-local"

    monkeypatch.setattr(wc, "ollama_chat", fake_ollama)
    r = client.post("/api/chat", json={"message": "salut"})
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    assert body["reply"] == "bonjour-local"
    assert body["surface"] == "chat"


def test_chat_post_ollama_down_is_err_not_exception(monkeypatch):
    client, wc = _client(monkeypatch, "1")
    monkeypatch.setattr(wc, "ollama_chat", lambda *a, **k: "")
    r = client.post("/api/chat", json={"message": "salut"})
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is False
    assert body.get("code") == "ollama_down"


def test_no_kernel_tools_on_chat_surface(monkeypatch):
    client, _wc = _client(monkeypatch, "1")
    r = client.post("/api/kernel/tools/call", json={"name": "exec"})
    assert r.status_code == 404
