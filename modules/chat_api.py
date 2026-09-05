#!/usr/bin/env python3
"""
modules/chat_api.py — Endpoint de chat pour access depuis iPhone.
Adapté pour usage mobile : expose /api/v1/chat avec Ollama via kernel/llm_router.py.

Trust=0 : lecture seule, pas de mutation, bind local + réseau privé.
"""

from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

PORT_DEFAULT = 8892  # Port dédié pour le chat (à side de public_api.py 8890)


class _ChatHandler(BaseHTTPRequestHandler):
    """Handler pour l'API de chat."""

    def log_message(self, *args):
        pass  # Silencieux par défaut

    def _json(self, data: dict, code: int = 200):
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """Endpoints GET : health, status."""
        path = self.path.split("?")[0].rstrip("/")
        try:
            if path in ("/api/v1/health", "/api/v1/status"):
                self._json(self._get_status())
            elif path == "/api/v1/models":
                self._json(self._get_models())
            else:
                self._json({"ok": False, "error": f"Route inconnue: {path}"}, 404)
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)[:160]}, 500)

    def do_POST(self):
        """Endpoint POST : /api/v1/chat pour envoyer un message."""
        path = self.path.split("?")[0].rstrip("/")
        try:
            if path == "/api/v1/chat":
                length = int(self.headers.get("Content-Length", 0))
                payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
                messages = payload.get("messages", [{"role": "user", "content": payload.get("message", "")}])
                model = payload.get("model", payload.get("model_name", "qwen3.8-27b"))
                stream = payload.get("stream", False)
                self._json(self._chat(messages, model, stream))
            else:
                self._json({"ok": False, "error": f"Route inconnue: {path}"}, 404)
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)[:160]}, 500)

    def _get_status(self) -> dict:
        """Retourne l'état du service de chat."""
        return {
            "ok": True,
            "service": "chat-api",
            "port": PORT_DEFAULT,
            "version": "v1",
            "timestamp": time.time(),
            "models_available": self._get_models().get("models", []),
        }

    def _get_models(self) -> dict:
        """Liste les modèles disponibles via Ollama."""
        try:
            import urllib.request
            req = urllib.request.Request("http://localhost:11434/api/tags")
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                models = [m["name"] for m in data.get("models", [])]
                return {"ok": True, "models": models}
        except Exception:
            return {"ok": False, "models": [], "error": "Ollama non joignable"}

    def _chat(self, messages: list, model: str, stream: bool) -> dict:
        """Envoie un message à Ollama et retourne la réponse."""
        try:
            import urllib.request
            import urllib.parse

            payload = {
                "model": model,
                "messages": messages,
                "stream": stream,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "num_ctx": 4096,
                },
            }

            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                "http://localhost:11434/api/chat",
                data=data,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": "Bearer 123",  # Pas de véritable auth ici, simplifié
                },
                method="POST",
            )

            with urllib.request.urlopen(req, timeout=120) as resp:
                if stream:
                    # Streaming : on accumule les réponses
                    response_text = ""
                    for line in resp:
                        if line:
                            chunk = json.loads(line.decode("utf-8").strip())
                            if chunk.get("type") == "content":
                                response_text += chunk.get("content", "")
                    return {
                        "ok": True,
                        "response": response_text,
                        "model": model,
                        "stream": True,
                    }
                else:
                    result = json.loads(resp.read().decode("utf-8"))
                    response = result.get("message", {}).get("content", "")
                    return {
                        "ok": True,
                        "response": response,
                        "model": model,
                        "usage": result.get("usage", {}),
                    }

        except Exception as exc:
            return {"ok": False, "error": str(exc)[:160], "model": model}


_server: Optional[ThreadingHTTPServer] = None
_thread: Optional[threading.Thread] = None


def start(port: int = PORT_DEFAULT, host: str = "0.0.0.0") -> Dict[str, Any]:
    """Démarre l'API de chat (idempotent). Retourne {ok, port, url}."""
    global _server, _thread
    if _server is not None:
        return {"ok": True, "already": True, "port": port, "url": f"http://{host}:{port}/"}
    try:
        _server = ThreadingHTTPServer((host, port), _ChatHandler)
        _server.daemon_threads = True
        _thread = threading.Thread(target=_server.serve_forever, name="chat-api", daemon=True)
        _thread.start()
        return {"ok": True, "port": port, "url": f"http://{host}:{port}/api/v1/health"}
    except Exception as exc:
        _server = None
        return {"ok": False, "error": f"Démarrage échoué: {exc}"}


def stop() -> Dict[str, Any]:
    """Arrête l'API de chat."""
    global _server, _thread
    if _server is not None:
        try:
            _server.shutdown()
        except Exception:
            pass
        try:
            _server.server_close()
        except Exception:
            pass
        _server, _thread = None, None
    return {"ok": True}


def status() -> Dict[str, Any]:
    return {"module": "chat_api.py", "running": _server is not None, "port": PORT_DEFAULT}


if __name__ == "__main__":
    import sys
    import time

    print("🚀 Démarrage de l'API de chat...")
    result = start()
    print(json.dumps(result, indent=2, ensure_ascii=False))

    if result.get("ok"):
        print(f"\n✅ API de chat disponible sur : {result['url']}")
        print("📱 Pour tester depuis iPhone (même réseau) :")
        print(f"   http://<IP-WSL2>:8892/")

        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            print("\n🛑 Arrêt de l'API...")
            stop()
