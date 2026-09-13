"""Client HTTP Open Notebook (lfnovo/open-notebook) — sidecar local.

Lit la config via core.gaia_common.cfg('open_notebook'). Jamais d'exception
vers l'appelant : contrat {"ok": bool, ...}. L'UI Opal reste utilisable
si Docker / l'API sont down.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

import gaia_common as gc

OPEN_NOTEBOOK_DEFAULTS: dict[str, Any] = {
    "enabled": True,
    "api_base": "http://127.0.0.1:5055",
    "ui_url": "http://127.0.0.1:8502",
    "password": "",
    "compose_dir": "deploy/open-notebook",
    "ollama_via": "http://host.docker.internal:11434",
    "default_notebook": "Gaia",
}


def open_notebook_cfg() -> dict[str, Any]:
    """Fusionne DEFAULTS + clé `open_notebook` de gaia.json."""
    merged = dict(OPEN_NOTEBOOK_DEFAULTS)
    raw = gc.cfg("open_notebook", None)
    if isinstance(raw, dict):
        for key, value in raw.items():
            if value is not None:
                merged[key] = value
    return merged


def get_client(cfg: dict[str, Any] | None = None) -> "OpenNotebookClient":
    return OpenNotebookClient(cfg=cfg)


class OpenNotebookClient:
    """Client REST Open Notebook (API :5055, UI :8502)."""

    def __init__(self, cfg: dict[str, Any] | None = None):
        self.cfg = dict(cfg) if cfg is not None else open_notebook_cfg()
        self.api_base = str(self.cfg.get("api_base") or OPEN_NOTEBOOK_DEFAULTS["api_base"]).rstrip("/")
        self.password = str(self.cfg.get("password") or "").strip()

    def is_enabled(self) -> bool:
        return bool(self.cfg.get("enabled", True))

    def ui_url(self) -> str:
        return str(self.cfg.get("ui_url") or OPEN_NOTEBOOK_DEFAULTS["ui_url"]).rstrip("/")

    def default_notebook_name(self) -> str:
        return str(self.cfg.get("default_notebook") or OPEN_NOTEBOOK_DEFAULTS["default_notebook"]).strip() or "Gaia"

    def compose_dir(self) -> str:
        return str(self.cfg.get("compose_dir") or OPEN_NOTEBOOK_DEFAULTS["compose_dir"])

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.password:
            headers["Authorization"] = f"Bearer {self.password}"
            headers["X-Password"] = self.password
        return headers

    def _request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
        timeout: float = 4.0,
    ) -> dict[str, Any]:
        url = self.api_base + path
        data = None
        headers = self._headers()
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status = int(getattr(resp, "status", 200) or 200)
                raw = resp.read().decode("utf-8", "replace")
            return self._decode(raw, status)
        except urllib.error.HTTPError as exc:
            raw = ""
            try:
                raw = exc.read().decode("utf-8", "replace")
            except Exception:
                raw = ""
            payload = self._parse_payload(raw)
            detail = ""
            if isinstance(payload, dict):
                detail = str(payload.get("detail") or payload.get("error") or "")
            return gc.err(detail or f"HTTP {exc.code}", status=exc.code, data=payload)
        except Exception as exc:
            return gc.err(str(exc)[:160])

    def _parse_payload(self, raw: str) -> Any:
        if not (raw or "").strip():
            return {}
        try:
            return json.loads(raw)
        except Exception:
            return {"raw": raw[:400]}

    def _decode(self, raw: str, status: int) -> dict[str, Any]:
        payload = self._parse_payload(raw)
        if status < 200 or status >= 300:
            detail = ""
            if isinstance(payload, dict):
                detail = str(payload.get("detail") or payload.get("error") or "")
            return gc.err(detail or f"HTTP {status}", status=status, data=payload)
        if isinstance(payload, dict):
            return gc.ok(data=payload, **{k: v for k, v in payload.items() if k != "ok"})
        return gc.ok(data=payload)

    def health(self, timeout: float = 2.0) -> dict[str, Any]:
        res = self._request("GET", "/health", timeout=timeout)
        if res.get("ok"):
            status = res.get("status") or (res.get("data") or {}).get("status") or "healthy"
            return gc.ok(status=status, data=res.get("data") if isinstance(res.get("data"), dict) else {"status": status})
        return res

    def list_notebooks(self) -> dict[str, Any]:
        res = self._request("GET", "/api/notebooks")
        if not res.get("ok"):
            return res
        payload = res.get("data")
        notebooks = payload if isinstance(payload, list) else (payload or {}).get("notebooks") or []
        return gc.ok(notebooks=list(notebooks), data=notebooks)

    def create_notebook(self, name: str, description: str = "") -> dict[str, Any]:
        title = (name or "").strip() or self.default_notebook_name()
        res = self._request(
            "POST",
            "/api/notebooks",
            body={"name": title, "description": description or ""},
        )
        if not res.get("ok"):
            return res
        notebook = res.get("data") if isinstance(res.get("data"), dict) else {
            k: res[k] for k in ("id", "name", "description") if k in res
        }
        return gc.ok(notebook=notebook, data=notebook)

    def list_sources(self, notebook_id: str | None = None) -> dict[str, Any]:
        path = "/api/sources"
        if notebook_id:
            # Les ids Surreal (`notebook:abc`) restent lisibles — l'API les documente ainsi.
            path += "?notebook_id=" + urllib.parse.quote(str(notebook_id), safe=":")
        res = self._request("GET", path)
        if not res.get("ok"):
            return res
        payload = res.get("data")
        if isinstance(payload, list):
            sources = payload
        elif isinstance(payload, dict):
            sources = payload.get("sources") or payload.get("items") or payload.get("results") or []
        else:
            sources = []
        return gc.ok(sources=list(sources), data=sources)

    def add_text_source(
        self,
        content: str,
        notebook_id: str | None = None,
        title: str = "",
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "type": "text",
            "content": content,
            "title": title or "Note Gaia",
        }
        if notebook_id:
            body["notebook_id"] = notebook_id
            body["notebooks"] = [notebook_id]
        res = self._request("POST", "/api/sources", body=body, timeout=20.0)
        if not res.get("ok"):
            return res
        source = res.get("data") if isinstance(res.get("data"), dict) else res
        return gc.ok(source=source, data=source)

    def search(
        self,
        query: str,
        notebook_id: str | None = None,
        search_type: str = "text",
        limit: int = 20,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "query": query,
            "type": search_type or "text",
            "limit": int(limit),
        }
        if notebook_id:
            body["notebook_id"] = notebook_id
        res = self._request("POST", "/api/search", body=body, timeout=20.0)
        if not res.get("ok"):
            return res
        payload = res.get("data") if isinstance(res.get("data"), dict) else {}
        results = payload.get("results") or res.get("results") or []
        return gc.ok(
            results=results,
            total_count=payload.get("total_count", len(results)),
            search_type=payload.get("search_type", search_type),
            data=payload,
        )

    def model_defaults(self) -> dict[str, Any]:
        return self._request("GET", "/api/models/defaults")

    def ask(
        self,
        question: str,
        notebook_id: str | None = None,
        models: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Ask puis repli search si les modèles ne sont pas configurés."""
        chat_id = ""
        if models:
            chat_id = str(models.get("strategy_model") or models.get("default_chat_model") or "").strip()
        if not chat_id:
            defaults = self.model_defaults()
            if defaults.get("ok"):
                payload = defaults.get("data") if isinstance(defaults.get("data"), dict) else defaults
                chat_id = str(
                    payload.get("default_chat_model")
                    or payload.get("default_transformation_model")
                    or ""
                ).strip()
        if chat_id:
            body: dict[str, Any] = {
                "question": question,
                "strategy_model": chat_id,
                "answer_model": chat_id,
                "final_answer_model": chat_id,
            }
            if notebook_id:
                body["notebook_id"] = notebook_id
            asked = self._request("POST", "/api/search/ask/simple", body=body, timeout=60.0)
            if asked.get("ok"):
                payload = asked.get("data") if isinstance(asked.get("data"), dict) else asked
                answer = payload.get("answer") or asked.get("answer") or ""
                return gc.ok(answer=answer, question=question, data=payload)
        search_res = self.search(question, notebook_id=notebook_id)
        if not search_res.get("ok"):
            return search_res
        return gc.ok(
            fallback="search",
            answer="",
            question=question,
            results=search_res.get("results") or [],
            data=search_res.get("data"),
        )


def test_mode_skips_live_http() -> bool:
    if os.environ.get("GAIA_OPEN_NOTEBOOK_LIVE") == "1":
        return False
    return os.environ.get("GAIA_TEST_MODE") == "1" or os.environ.get("GAIA_SIM") == "1"
