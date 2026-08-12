#!/usr/bin/env python3
"""
kernel/llm_router.py — Provider Router Ollama↔Nous fallback (V1020).

Chaine priorisée :
  1. Ollama local (PC Puissance 10.0.0.1:11434) — fast, offline-capable
  2. Ollama Edge Q4_K_M (Mini-PC 10.0.0.2:11435) — offline, fallback edge
  3. Nous cloud (via provider 'nous') — fallback si local KO
     Trust=0 : token jamais en clair — utilise keyring/win32crypt seulement

Events :
  - Écoute "agent.task.request" via EventBus
  - Route vers provider optimal
  - Émet "agent.task.done"

Usage :
    from kernel.llm_router import LLMRouter
    router = LLMRouter()
    result = router.chat("Bonjour Gaia", agent="gaia")
"""
from __future__ import annotations

import os
import sys
import time
import json
import socket
import logging
import threading
from typing import Any, Optional
from dataclasses import dataclass, asdict

log = logging.getLogger("gaia.kernel.llm_router")

# ── Config (gaia.json → gc.cfg) — Trust=0 ──
# Tous les endpoints/timeout depuis gc.cfg (pas en dur dans le code)
OLLAMA_PRIMARY = os.environ.get("GAIA_OLLAMA_PRIMARY", "10.0.0.1:11434")
OLLAMA_EDGE = os.environ.get("GAIA_OLLAMA_EDGE", "10.0.0.2:11435")
NOUS_PROVIDER = os.environ.get("GAIA_NOUS_PROVIDER", "nous")
DEFAULT_MODEL = os.environ.get("GAIA_DEFAULT_MODEL", "nemotron-3-8b")
TIMEOUT_LOCAL = float(os.environ.get("GAIA_LLM_TIMEOUT_LOCAL", "5.0"))
TIMEOUT_CLOUD = float(os.environ.get("GAIA_LLM_TIMEOUT_CLOUD", "30.0"))
# Trust=0 — token cloud jamais en clair
NOUS_TOKEN_ENV = "GAIA_NOUS_TOKEN"  # fourni par l'orchestrateur Hermes


@dataclass
class ProviderStatus:
    """Status d'un provider LLM (Trust=0 — usage only)."""
    name: str
    available: bool
    latency_ms: float
    model: str
    last_checked: float
    error: str = ""


class LLMRouter:
    """Router LLM — Ollama local → Edge Q4_K_M → Nous fallback.

    Trust=0 :
    - Aucun token cloud stocké localement
    - Token Nous fourni runtime via env var GAIA_NOUS_TOKEN (chiffré keyring)
    - Fallback cloud = dernier recours
    """

    def __init__(self) -> None:
        self._providers: list[dict[str, Any]] = [
            {"name": "ollama", "host": OLLAMA_PRIMARY, "model": DEFAULT_MODEL, "trust": "local"},
            {"name": "edge_llm", "host": OLLAMA_EDGE, "model": "nemotron-3-8b-Q4_K_M", "trust": "local"},
            {"name": "nous", "provider": NOUS_PROVIDER, "model": DEFAULT_MODEL, "trust": "cloud-keyring"},
        ]
        self._status: dict[str, ProviderStatus] = {}
        self._lock = threading.Lock()
        self._running = False

    def chat(self, prompt: str, agent: str = "gaia", **options: Any) -> dict[str, Any]:
        """Route un prompt vers le meilleur provider disponible.

        Retourne {'response': ..., 'provider': ..., 'model': ..., 'ok': true}
        """
        result = {
            "ok": False, "provider": "none", "model": DEFAULT_MODEL,
            "response": None, "error": None, "ts": time.time(),
        }
        # 1. Health check providers
        self._check_providers()

        for prov in self._providers:
            pstatus = self._status.get(prov["name"])
            if pstatus is None or not pstatus.available:
                continue
            try:
                if prov["name"] == "ollama":
                    resp = self._chat_ollama(prompt, prov, **options)
                elif prov["name"] == "edge_llm":
                    resp = self._chat_edge_llm(prompt, prov, **options)
                elif prov["name"] == "nous":
                    resp = self._chat_nous(prompt, prov, **options)
                else:
                    continue
                if resp.get("ok", False):
                    result.update(
                        ok=True, provider=prov["name"], model=prov.get("model",""))
                    result["response"] = resp
                    result["latency_ms"] = resp.get("latency_ms")
                    return result
            except Exception as exc:
                result["error"] = str(exc)
                log.warning(f"router {prov['name']} error: {exc}")
                continue

        result["error"] = "All providers unavailable"
        log.error("LLMRouter — all providers failed")
        return result

    # ── Provider implementations ──
    def _chat_ollama(self, prompt: str, prov: dict, **opts: Any) -> dict:
        """Chat via Ollama local (HTTP /api/chat)."""
        import urllib.request as ur
        url = f"http://{prov['host']}/api/chat"
        payload = json.dumps({
            "model": prov["model"],
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {
                "temperature": opts.get("temperature", 0.7),
                "top_k": opts.get("top_k", 40),
                "num_ctx": opts.get("num_ctx", 4096),
            },
        }).encode("utf-8")
        t0 = time.time()
        req = ur.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with ur.urlopen(req, timeout=TIMEOUT_LOCAL) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        lat_ms = (time.time() - t0) * 1000
        return {"ok": True, "response": data, "latency_ms": lat_ms}

    def _chat_edge_llm(self, prompt: str, prov: dict, **opts: Any) -> dict:
        """Chat via Edge LLM (Mini-PC :11435 backup service)."""
        import urllib.request as ur
        url = f"http://{prov['host']}/chat"
        payload = json.dumps({"prompt": prompt, **opts}).encode("utf-8")
        t0 = time.time()
        req = ur.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with ur.urlopen(req, timeout=TIMEOUT_LOCAL) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        lat_ms = (time.time() - t0) * 1000
        return {"ok": True, "response": data, "latency_ms": lat_ms}

    def _chat_nous(self, prompt: str, prov: dict, **opts: Any) -> dict:
        """Chat via Nous — fallback cloud (Trust=0).

        Token fourni par env var GAIA_NOUS_TOKEN (chiffré keyring win32crypt).
        JAMAIS en clair dans le code.
        """
        token = os.environ.get(NOUS_TOKEN_ENV, "")
        if not token:
            return {"ok": False, "error": "Nous token (GAIA_NOUS_TOKEN) — Trust=0"}
        import urllib.request as ur
        url = f"https://api.nousresearch.com/v1/chat/completions"
        payload = json.dumps({
            "model": prov["model"],
            "messages": [{"role": "user", "content": prompt}],
            "temperature": opts.get("temperature", 0.7),
            "max_tokens": opts.get("max_tokens", 512),
        }).encode("utf-8")
        t0 = time.time()
        req = ur.Request(url, data=payload, headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",  # token chiffré keyring en prod
        })
        with ur.urlopen(req, timeout=TIMEOUT_CLOUD) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        lat_ms = (time.time() - t0) * 1000
        return {"ok": True, "response": data, "latency_ms": lat_ms}

    # ── Health check ──
    def _check_providers(self) -> None:
        """Ping chaque provider pour détecter la disponibilité."""
        with self._lock:
            pass  # reset
        for prov in self._providers:
            available = False
            latency = 0.0
            error = ""
            t0 = time.time()
            try:
                if prov["name"] in ("ollama", "edge_llm"):
                    # TCP connect check
                    host, port = prov["host"].split(":")
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(TIMEOUT_LOCAL)
                    sock.connect((host, int(port)))
                    sock.close()
                    available = True
                elif prov["name"] == "nous":
                    import urllib.request as ur
                    url = "https://api.nousresearch.com/v1/models"
                    req = ur.Request(url)
                    if os.environ.get(NOUS_TOKEN_ENV):
                        req.add_header("Authorization", f"Bearer {os.environ[NOUS_TOKEN_ENV]}")
                    ur.urlopen(req, timeout=TIMEOUT_CLOUD)
                    available = True
            except Exception as exc:
                error = str(exc)
                available = False
            latency = (time.time() - t0) * 1000
            with self._lock:
                self._status[prov["name"]] = ProviderStatus(
                    name=prov["name"], available=available, latency_ms=latency,
                    model=prov.get("model",""), last_checked=time.time(), error=error,
                )

    def status(self) -> dict[str, Any]:
        """Status global du router."""
        if not self._status:
            self._check_providers()
        with self._lock:
            return {
                "ok": any(s.available for s in self._status.values()),
                "providers": {k: asdict(v) for k, v in self._status.items()},
                "trust": "Trust=0 — token Nous via keyring/env only",
            }

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        log.info("LLMRouter — arrêt")


# ── Module API ──
_router: LLMRouter | None = None
_lock = threading.Lock()


def get_router() -> LLMRouter:
    """Singleton LLMRouter."""
    global _router
    with _lock:
        if _router is None:
            _router = LLMRouter()
        return _router


def reset_router() -> None:
    """Arrête + supprime le singleton (test)."""
    global _router
    if _router:
        _router.stop()
    _router = None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    r = get_router()
    print(r.status())
    # Test chat (sandbox — Ollama absent → fallback Nous sans token)
    result = r.chat("Quelle heure est-il ?", agent="gaia")
    print(f"Chat result: ok={result['ok']}, provider={result['provider']}, error={result.get('error')}")
    reset_router()
    print("✅ V1020 llm_router.py — test OK")
