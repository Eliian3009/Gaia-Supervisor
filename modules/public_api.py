"""modules/public_api.py — V172 : API publique.

Expose les services Gaia via HTTP JSON (stdlib, zéro dépendance) — une
interface stable et documentée pour les intégrations externes (scripts,
applications, mobile V149) :

  GET  /api/v1/health        : état global (V145) + autodiag (V168)
  GET  /api/v1/status        : statuts des modules clés
  GET  /api/v1/memory/search : recherche mémoire unifiée (V167)
  POST /api/v1/memory        : enregistre un souvenir (V167)
  GET  /api/v1/rules         : règles d'automatisation (V148)
  POST /api/v1/rules/:id/toggle : active/désactive une règle
  GET  /api/v1/marketplace   : catalogue (V171)

Sécurité Trust=0 :
  - Bind 127.0.0.1 par défaut (Tailscale pour l'accès distant).
  - Lecture seule sauf POST explicites (jamais de mutation en GET).
  - Erreurs JSON propres, jamais de traceback exposé.
"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

PORT_DEFAULT = 8890


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, data: dict, code: int = 200):
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0].rstrip("/")
        try:
            if path in ("/api/v1/health", "/api/v1/status"):
                from core import auto_diag as ad
                self._json(ad.run())
            elif path == "/api/v1/memory/search":
                import urllib.parse
                q = urllib.parse.parse_qs(self.path.split("?", 1)[1]).get("q", [""])[0]
                from core import unified_memory as um
                self._json(um.recall(q, limit=6))
            elif path == "/api/v1/rules":
                from core import automation_rules as ar
                self._json({"ok": True, "rules": ar.list_rules()})
            elif path == "/api/v1/marketplace":
                from core import marketplace as mk
                self._json({"ok": True, "items": mk.list_all()})
            else:
                self._json({"ok": False, "error": f"route inconnue: {path}"}, 404)
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)[:160]}, 500)

    def do_POST(self):
        path = self.path.split("?")[0].rstrip("/")
        try:
            if path == "/api/v1/memory":
                length = int(self.headers.get("Content-Length", 0))
                payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
                from core import unified_memory as um
                self._json(um.remember(payload.get("kind", "episodic"),
                                       **{k: v for k, v in payload.items() if k != "kind"}))
            elif path.startswith("/api/v1/rules/") and path.endswith("/toggle"):
                rid = path.split("/")[-2]
                from core import automation_rules as ar
                rules = ar.list_rules()
                cur = next((r for r in rules if r["id"] == rid), None)
                if cur is None:
                    self._json({"ok": False, "error": "règle inconnue"}, 404)
                    return
                self._json(ar.set_active(rid, not cur.get("actif", True)))
            else:
                self._json({"ok": False, "error": f"route inconnue: {path}"}, 404)
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)[:160]}, 500)


_server: Optional[ThreadingHTTPServer] = None
_thread: Optional[threading.Thread] = None


def start(port: int = PORT_DEFAULT, host: str = "127.0.0.1") -> Dict[str, Any]:
    global _server, _thread
    if _server is not None:
        return {"ok": True, "already": True, "port": port, "url": f"http://{host}:{port}/"}
    try:
        _server = ThreadingHTTPServer((host, port), _Handler)
        _server.daemon_threads = True
        _thread = threading.Thread(target=_server.serve_forever,
                                   name="public-api", daemon=True)
        _thread.start()
        return {"ok": True, "port": port, "url": f"http://{host}:{port}/api/v1/health"}
    except Exception as exc:
        _server = None
        return {"ok": False, "error": f"démarrage: {exc}"}


def stop() -> Dict[str, Any]:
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
    return {"module": "public_api.py", "running": _server is not None,
            "port": PORT_DEFAULT, "version": "v1"}


if __name__ == "__main__":
    import json
    r = start()
    print(json.dumps(r, indent=2, ensure_ascii=False))
    if r.get("ok"):
        import time
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            stop()
