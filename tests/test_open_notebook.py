"""Client Open Notebook — HTTP mocké, pas de Docker en CI.

TDD : le client lit gaia.json / gc.cfg, contracte ok/err, ne lève jamais
si l'API est down.
"""
from __future__ import annotations

import json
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


class _FakeResp:
    def __init__(self, payload, status=200):
        if isinstance(payload, (bytes, bytearray)):
            self._raw = bytes(payload)
        else:
            self._raw = json.dumps(payload).encode("utf-8")
        self.status = status

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _cfg(**overrides):
    base = {
        "enabled": True,
        "api_base": "http://127.0.0.1:5055",
        "ui_url": "http://127.0.0.1:8502",
        "password": "",
        "compose_dir": "deploy/open-notebook",
        "ollama_via": "http://host.docker.internal:11434",
        "default_notebook": "Gaia",
    }
    base.update(overrides)
    return base


def test_open_notebook_cfg_merges_defaults():
    from modules.open_notebook_client import OPEN_NOTEBOOK_DEFAULTS, open_notebook_cfg

    with patch("modules.open_notebook_client.gc.cfg", return_value={"api_base": "http://10.0.0.1:5055"}):
        cfg = open_notebook_cfg()
    assert cfg["api_base"] == "http://10.0.0.1:5055"
    assert cfg["ui_url"] == OPEN_NOTEBOOK_DEFAULTS["ui_url"]
    assert cfg["default_notebook"] == "Gaia"
    assert cfg["enabled"] is True


def test_health_ok_when_api_returns_healthy():
    from modules.open_notebook_client import OpenNotebookClient

    def _open(req, timeout=None):
        assert req.full_url.endswith("/health")
        assert req.get_method() == "GET"
        return _FakeResp({"status": "healthy"})

    client = OpenNotebookClient(cfg=_cfg())
    with patch("urllib.request.urlopen", side_effect=_open):
        res = client.health()
    assert res["ok"] is True
    assert res.get("status") == "healthy" or (res.get("data") or {}).get("status") == "healthy"


def test_health_err_when_connection_refused_does_not_raise():
    from modules.open_notebook_client import OpenNotebookClient

    def _refused(*_a, **_k):
        raise ConnectionRefusedError(111, "Connection refused")

    client = OpenNotebookClient(cfg=_cfg())
    with patch("urllib.request.urlopen", side_effect=_refused):
        res = client.health()
    assert res["ok"] is False
    assert "error" in res
    assert "refus" in res["error"].lower() or "111" in res["error"] or "connect" in res["error"].lower()


def test_list_and_create_notebooks():
    from modules.open_notebook_client import OpenNotebookClient

    seen = []

    def _open(req, timeout=None):
        seen.append((req.get_method(), req.full_url, req.data))
        if req.get_method() == "GET":
            return _FakeResp([{"id": "notebook:1", "name": "Gaia", "source_count": 0}])
        body = json.loads(req.data.decode("utf-8"))
        assert body["name"] == "Recherche"
        return _FakeResp({"id": "notebook:2", "name": "Recherche", "description": ""})

    client = OpenNotebookClient(cfg=_cfg())
    with patch("urllib.request.urlopen", side_effect=_open):
        listed = client.list_notebooks()
        created = client.create_notebook("Recherche")
    assert listed["ok"] is True
    notebooks = listed.get("notebooks") or listed.get("data")
    assert notebooks[0]["name"] == "Gaia"
    assert created["ok"] is True
    created_nb = created.get("notebook") or created.get("data")
    assert created_nb["id"] == "notebook:2"
    assert any(m == "POST" and "/api/notebooks" in u for m, u, _ in seen)


def test_list_and_add_text_source():
    from modules.open_notebook_client import OpenNotebookClient

    def _open(req, timeout=None):
        if req.get_method() == "GET":
            assert "notebook_id=notebook:1" in req.full_url
            return _FakeResp([{"id": "source:1", "title": "Note"}])
        body = json.loads(req.data.decode("utf-8"))
        assert body["type"] == "text"
        assert body["content"] == "bonjour"
        assert body["notebook_id"] == "notebook:1"
        return _FakeResp({"id": "source:2", "title": "Brouillon"})

    client = OpenNotebookClient(cfg=_cfg())
    with patch("urllib.request.urlopen", side_effect=_open):
        listed = client.list_sources(notebook_id="notebook:1")
        added = client.add_text_source("bonjour", notebook_id="notebook:1", title="Brouillon")
    assert listed["ok"] is True
    sources = listed.get("sources") or listed.get("data")
    assert sources[0]["id"] == "source:1"
    assert added["ok"] is True


def test_search_posts_query():
    from modules.open_notebook_client import OpenNotebookClient

    def _open(req, timeout=None):
        body = json.loads(req.data.decode("utf-8"))
        assert body["query"] == "Trust=0"
        assert "/api/search" in req.full_url
        return _FakeResp({"results": [{"title": "doc"}], "total_count": 1, "search_type": "text"})

    client = OpenNotebookClient(cfg=_cfg())
    with patch("urllib.request.urlopen", side_effect=_open):
        res = client.search("Trust=0", notebook_id="notebook:1")
    assert res["ok"] is True
    results = res.get("results") or (res.get("data") or {}).get("results")
    assert results[0]["title"] == "doc"


def test_ask_uses_simple_endpoint_when_defaults_present():
    from modules.open_notebook_client import OpenNotebookClient

    calls = []

    def _open(req, timeout=None):
        calls.append(req.full_url)
        if req.full_url.endswith("/api/models/defaults"):
            return _FakeResp({"default_chat_model": "model:chat"})
        if "/search/ask/simple" in req.full_url:
            body = json.loads(req.data.decode("utf-8"))
            assert body["question"] == "Qu'est-ce que Gaia ?"
            assert body["strategy_model"] == "model:chat"
            return _FakeResp({"answer": "Un compagnon local.", "question": body["question"]})
        raise AssertionError(f"unexpected {req.full_url}")

    client = OpenNotebookClient(cfg=_cfg())
    with patch("urllib.request.urlopen", side_effect=_open):
        res = client.ask("Qu'est-ce que Gaia ?", notebook_id="notebook:1")
    assert res["ok"] is True
    assert "compagnon" in (res.get("answer") or (res.get("data") or {}).get("answer", ""))
    assert any("/search/ask/simple" in u for u in calls)


def test_ask_falls_back_to_search_when_models_missing():
    from modules.open_notebook_client import OpenNotebookClient

    def _open(req, timeout=None):
        if req.full_url.endswith("/api/models/defaults"):
            return _FakeResp({"default_chat_model": None})
        if req.full_url.rstrip("/").endswith("/api/search"):
            return _FakeResp({"results": [{"title": "hit"}], "total_count": 1, "search_type": "text"})
        raise AssertionError(req.full_url)

    client = OpenNotebookClient(cfg=_cfg())
    with patch("urllib.request.urlopen", side_effect=_open):
        res = client.ask("quoi ?")
    assert res["ok"] is True
    assert res.get("fallback") == "search" or (res.get("results") or (res.get("data") or {}).get("results"))


def test_password_sent_as_bearer_and_x_password():
    from modules.open_notebook_client import OpenNotebookClient

    headers_seen = []

    def _open(req, timeout=None):
        headers_seen.append({k.lower(): v for k, v in req.header_items()})
        return _FakeResp({"status": "healthy"})

    client = OpenNotebookClient(cfg=_cfg(password="secret-onb"))
    with patch("urllib.request.urlopen", side_effect=_open):
        client.health()
    merged = {k: v for h in headers_seen for k, v in h.items()}
    assert merged.get("authorization") == "Bearer secret-onb"
    assert merged.get("x-password") == "secret-onb"


def test_defaults_expose_open_notebook_key():
    from core.gaia_common import DEFAULTS

    onb = DEFAULTS["open_notebook"]
    assert onb["api_base"] == "http://127.0.0.1:5055"
    assert onb["ui_url"] == "http://127.0.0.1:8502"
    assert onb["compose_dir"] == "deploy/open-notebook"
    assert onb["ollama_via"] == "http://host.docker.internal:11434"
    assert onb["default_notebook"]
    assert "password" in onb


def test_compose_uses_host_ollama_not_nested_container():
    compose = (ROOT / "deploy" / "open-notebook" / "docker-compose.yml").read_text(encoding="utf-8")
    assert "lfnovo/open_notebook" in compose or "lfnovo/open-notebook" in compose
    assert "surrealdb" in compose
    assert "8502:8502" in compose
    assert "5055:5055" in compose
    assert "host.docker.internal" in compose
    assert "host-gateway" in compose
    # Pas de sidecar Ollama : on utilise l'Ollama hôte
    assert "image: ollama/ollama" not in compose
    assert "D:\\" not in compose


def test_env_example_exists_and_gitignore_keeps_dotenv_out():
    example = ROOT / "deploy" / "open-notebook" / ".env.example"
    assert example.is_file()
    text = example.read_text(encoding="utf-8")
    assert "OPEN_NOTEBOOK_ENCRYPTION_KEY" in text
    assert "sk-" not in text
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in gitignore
    assert "!.env.example" in gitignore or "deploy/open-notebook/.env.example" in gitignore


def test_readme_documents_compose_up():
    readme = (ROOT / "deploy" / "open-notebook" / "README.md").read_text(encoding="utf-8")
    assert "docker compose up -d" in readme
    assert "127.0.0.1:8502" in readme
    assert "127.0.0.1:5055" in readme
    assert "host.docker.internal" in readme


def test_probe_open_notebook_skipped_in_test_mode():
    from core.live_status import live_services, probe_open_notebook

    with patch("urllib.request.urlopen", side_effect=AssertionError("pas d'HTTP")):
        snap = probe_open_notebook()
    assert snap["name"] == "Open Notebook"
    assert snap["ok"] is False
    services = live_services()
    names = [s["name"] for s in services]
    assert "Open Notebook" in names
    assert "Ollama" in names
