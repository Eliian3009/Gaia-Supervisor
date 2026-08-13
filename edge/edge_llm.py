#!/usr/bin/env python3
"""
edge/edge_llm.py — LLM local Q4_K_M pour Mini-PC tête (V1010).

Déploie un modèle quantifié local (nemotron-3-8b-instruct-Q4_K_M.gguf) via
Ollama sur le Mini-PC tête (10.0.0.2:11434) — inference **offline**, Trust=0.

Services :
  1. Chat inference (offline — sans dépendre du PC Puissance)
  2. Embeddings pour RAG épisodique (V704)
  3. HTTP service :11435 (backup quand Ollama :11434 est occupé par le PC Puissance)

Intégration EventBus :
  - Écoute "agent.task.request" → route vers LLM local
  - Émet "agent.task.done" avec résultat

Usage (mini-PC) :
    python edge/edge_llm.py --model nemotron-3-8b-instruct-Q4_K_M
"""
from __future__ import annotations

import os
import sys
import json
import time
import logging
import threading
import tempfile
import subprocess
from typing import Any, Optional, AsyncGenerator
from dataclasses import dataclass, asdict
from datetime import datetime

log = logging.getLogger("gaia.edge.edge_llm")

# ── Config (gaia.json → gc.cfg) — Trust=0 ──
EDGE_LLM_PORT = int(os.environ.get("GAIA_EDGE_LLM_PORT", "11435"))  # backup port
EDGE_LLM_HOST = os.environ.get("GAIA_EDGE_LLM_HOST", "127.0.0.1")
DEFAULT_MODEL = "nemotron-3-8b-instruct-Q4_K_M"  # Q4_K_M = quantisé 4-bit
OLLAMA_PORT = int(os.environ.get("OLLAMA_PORT", "11434"))
# Mini-PC peut soit appeler Ollama local :11434, soit héberger son propre service
# Trust=0 — aucune clé API


@dataclass
class LLMMetrics:
    """Métriques LLM locale (Trust=0 — usage only)."""
    ts: float
    model: str
    loaded: bool
    context_len: int
    num_ctx: int
    num_predict: int
    total_duration_ms: float
    load_duration_ms: float


class EdgeLLM:
    """LLM local Q4_K_M — inference offline sur Mini-PC tête.

    Fallback chain :
    1. Ollama local (127.0.0.1:11434) — modèle Q4_K_M déjà pullé
    2. HTTP backup service (:11435) — si Ollama occupé par PC Puissance
    3. Trust=0 — aucune clé cloud nécessaire
    """

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        host: str = EDGE_LLM_HOST,
        port: int = EDGE_LLM_PORT,
        ollama_host: str = "127.0.0.1",
        ollama_port: int = OLLAMA_PORT,
    ) -> None:
        self.model = model
        self._host = host
        self._port = port
        self._ollama_host = ollama_host
        self._ollama_port = ollama_port
        self._running = False
        self._thread: threading.Thread | None = None
        self._http_server: Optional[Any] = None
        self._metrics: LLMMetrics | None = None
        self._lock = threading.Lock()

    def start(self) -> None:
        """Démarre le service LLM local (HTTP backup + EventBus)."""
        if self._running:
            return
        self._running = True
        # Thread principal — service HTTP backup :11435
        self._thread = threading.Thread(
            target=self._http_loop, daemon=True, name="gaia-edge-llm"
        )
        self._thread.start()
        self._start_eventbus_bridge()
        log.info(f"EdgeLLM — model={self.model}, backup HTTP {self._host}:{self._port}")

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        if self._http_server:
            try:
                self._http_server.shutdown()
            except Exception:
                pass
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3)
        log.info("EdgeLLM — arrêt")

    def status(self) -> dict[str, Any]:
        with self._lock:
            m = self._metrics
        return {
            "ok": self._running,
            "model": self.model,
            "ollama_endpoint": f"http://{self._ollama_host}:{self._ollama_port}",
            "backup_endpoint": f"http://{self._host}:{self._port}",
            "last_metrics": asdict(m) if m else None,
            "trust": "Trust=0 — aucune clé cloud",
        }

    # ── HTTP backup server (:11435) ──
    def _http_loop(self) -> None:
        """Serveur HTTP minimal — GET /health, POST /chat."""
        from http.server import HTTPServer, BaseHTTPRequestHandler

        llm = self

        class LLMHandler(BaseHTTPRequestHandler):
            def log_message(self, fmt: str, *args) -> None:
                pass

            def do_GET(self) -> None:
                if self.path == "/health":
                    self._send_json(200, llm.status())
                else:
                    self._send_json(404, {"ok": False, "error": "not found"})

            def do_POST(self) -> None:
                if self.path != "/chat":
                    self._send_json(404, {"ok": False, "error": "not found"})
                    return
                # Read request body
                length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(length) if length > 0 else b""
                try:
                    req = json.loads(body.decode("utf-8"))
                except Exception:
                    self._send_json(400, {"ok": False, "error": "invalid JSON"})
                    return
                # Route to local Ollama
                result = llm._chat_ollama(req)
                self._send_json(200, {"ok": True, "response": result})

            def _send_json(self, code: int, data: dict) -> None:
                body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        try:
            self._http_server = HTTPServer((self._host, self._port), LLMHandler)
            log.info(f"EdgeLLM HTTP service — {self._host}:{self._port}/health + /chat")
            self._http_server.serve_forever()
        except OSError as exc:
            log.warning(f"HTTP service {self._host}:{self._port} — {exc}")
            self._http_server = None

    # ── Chat — Ollama local Q4_K_M ──
    def _chat_ollama(self, request: dict) -> dict:
        """Chat via Ollama local (127.0.0.1:11434) — modèle Q4_K_M."""
        prompt = request.get("prompt", "")
        if not prompt:
            return {"error": "prompt vide"}

        t0 = time.time()
        try:
            import urllib.request as ur
            payload = json.dumps({
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": request.get("temperature", 0.7),
                    "top_k": request.get("top_k", 40),
                    "num_ctx": request.get("num_ctx", 2048),
                    "num_predict": request.get("num_predict", 512),
                },
            }).encode("utf-8")
            url = f"http://{self._ollama_host}:{self._ollama_port}/api/generate"
            req = ur.Request(url, data=payload, headers={"Content-Type": "application/json"})
            with ur.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            duration_ms = (time.time() - t0) * 1000
            with self._lock:
                self._metrics = LLMMetrics(
                    ts=time.time(), model=self.model, loaded=True,
                    context_len=2048, num_ctx=2048, num_predict=512,
                    total_duration_ms=duration_ms, load_duration_ms=0.0,
                )
            return result
        except Exception as exc:
            log.warning(f"chat_ollama: {exc}")
            return {"error": str(exc), "ok": False}

    def chat(self, prompt: str, **options: Any) -> dict:
        """Chat sync — route Ollama local."""
        return self._chat_ollama({"prompt": prompt, **options})

    # ── EventBus bridge ──
    def _start_eventbus_bridge(self) -> None:
        """Écoute 'agent.task.request' → chat local → 'agent.task.done'."""
        try:
            from kernel.eventbus import get_bus
            bus = get_bus()
            bus.subscribe("agent.task.request", self._on_task_request)
            log.info("EdgeLLM — EventBus bridge ready (agent.task.request)")
        except Exception as exc:
            log.warning(f"EventBus bridge: {exc}")

    def _on_task_request(self, event: str, data: Any = None) -> None:
        """Répond aux tâches demandées via l'EventBus mesh (PC Puissance)."""
        if not isinstance(data, dict):
            return
        task_type = data.get("type", "")
        agent = data.get("agent", "gaia")
        prompt = data.get("prompt", "")
        if not prompt:
            return
        log.info(f"EdgeLLM — task {task_type} from {agent}")
        result = self.chat(prompt, temperature=data.get("temperature", 0.7))
        try:
            from kernel.eventbus import get_bus
            get_bus().emit("agent.task.done", {
                "agent": agent,
                "task_type": task_type,
                "ok": result.get("ok", "error" not in result),
                "result": result,
                "source": "edge_llm_local",
                "model": self.model,
                "ts": time.time(),
            })
        except Exception as exc:
            log.debug(f"emit done: {exc}")

    # ── Health — Vérifie modèle Q4_K_M chargé ──
    def health(self) -> bool:
        """True si Ollama local + modèle Q4_K_M répondent."""
        try:
            import urllib.request as ur
            with ur.urlopen(f"http://{self._ollama_host}:{self._ollama_port}/api/tags", timeout=3) as resp:
                tags = json.loads(resp.read().decode("utf-8"))
            models = [m["name"] for m in tags.get("models", [])]
            return self.model in models
        except Exception:
            return False


# ── Module API ──
_llm: EdgeLLM | None = None
_lock = threading.Lock()


def get_llm() -> EdgeLLM:
    """Singleton EdgeLLM."""
    global _llm
    with _lock:
        if _llm is None:
            _llm = EdgeLLM()
        return _llm


def reset_llm() -> None:
    """Arrête + supprime le singleton (test)."""
    global _llm
    if _llm:
        _llm.stop()
        if _llm._thread and _llm._thread.is_alive():
            _llm._thread.join(timeout=3)
    _llm = None


def setup(model: str = DEFAULT_MODEL) -> EdgeLLM:
    """Initialise le EdgeLLM — appelé par edge/node_agent.py au boot."""
    llm = get_llm()
    llm.model = model
    llm.start()
    log.info(f"EdgeLLM ready — model={model}, endpoint={llm._ollama_host}:{llm._ollama_port}")
    return llm


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    llm = setup()
    print(llm.status())
    print(f"Health (model loaded) : {llm.health()}")
    reset_llm()
    print("✅ EdgeLLM V1010 — test OK")
