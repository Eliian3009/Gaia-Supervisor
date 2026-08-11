"""modules/web_monitor.py — V186 : monitoring web.

Tableau de bord web léger au-dessus de l'API publique (V172) : sert une
page HTML autonome (aucune dépendance, aucun framework) qui interroge
l'API et affiche l'état du système en temps réel (auto-rafraîchi).

  - dashboard_html()  : génère le HTML du tableau de bord
  - start(port)       : sert /api (V172) + /dashboard sur localhost
  - status()          : état du serveur

Sécurité Trust=0 : bind 127.0.0.1 par défaut (accès via Tailscale),
page en lecture seule, aucune action mutante exposée par le dashboard.
"""
from __future__ import annotations

import html
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

PORT_DEFAULT = 8891


def _health() -> Dict[str, Any]:
    try:
        from core import auto_diag as ad
        return ad.run()
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:120]}


def dashboard_html() -> str:
    """Page HTML autonome (JS inline, aucune dépendance externe)."""
    h = _health()
    score = h.get("score", 0)
    checks = h.get("checks", {})
    rows = ""
    for name, c in checks.items():
        status = c.get("status", "?")
        color = {"ok": "#3ad29f", "warn": "#ffb454", "ko": "#ff6b6b"}.get(status, "#888")
        rows += (f"<tr><td>{html.escape(name)}</td>"
                 f"<td style='color:{color};font-weight:600'>{html.escape(status)}</td>"
                 f"<td>{html.escape(str(c.get('detail','')))}</td></tr>")
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gaia-Opal · Monitoring</title>
<style>
 body{{font-family:system-ui,Segoe UI,Arial;background:#0f1115;color:#e6e6e6;margin:0;padding:24px}}
 h1{{font-size:20px;margin:0 0 4px}}
 .sub{{color:#8a8f98;font-size:13px;margin-bottom:20px}}
 .score{{font-size:42px;font-weight:700;color:#3ad29f}}
 table{{width:100%;border-collapse:collapse;margin-top:16px}}
 th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid #1e222b;font-size:14px}}
 th{{color:#8a8f98;font-weight:500}}
 .card{{background:#161a22;border:1px solid #1e222b;border-radius:10px;padding:18px;display:inline-block;margin-bottom:18px}}
</style></head>
<body>
 <h1>🛰️ Gaia-Opal · Monitoring</h1>
 <div class="sub">Tableau de bord — données live (auto-diag V168)</div>
 <div class="card"><div class="score">{score}</div><div class="sub">score santé</div></div>
 <table><thead><tr><th>Service</th><th>État</th><th>Détail</th></tr></thead>
 <tbody>{rows}</tbody></table>
 <script>
  // auto-rafraîchissement silencieux (lecture seule)
  setTimeout(()=>location.reload(), 15000);
 </script>
</body></html>"""


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, body: bytes, code: int = 200, ctype: str = "text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0].rstrip("/")
        if path in ("", "/", "/dashboard"):
            self._send(dashboard_html().encode("utf-8"))
        elif path == "/api/v1/health":
            self._send(json.dumps(_health(), ensure_ascii=False, default=str).encode("utf-8"),
                       ctype="application/json; charset=utf-8")
        else:
            self._send(b'{"ok":false,"error":"route inconnue"}', code=404,
                       ctype="application/json; charset=utf-8")


_server: Optional[ThreadingHTTPServer] = None
_thread: Optional[threading.Thread] = None


def start(port: int = PORT_DEFAULT, host: str = "127.0.0.1") -> Dict[str, Any]:
    global _server, _thread
    if _server is not None:
        return {"ok": True, "already": True, "port": port,
                "url": f"http://{host}:{port}/dashboard"}
    try:
        _server = ThreadingHTTPServer((host, port), _Handler)
        _server.daemon_threads = True
        _thread = threading.Thread(target=_server.serve_forever,
                                   name="web-monitor", daemon=True)
        _thread.start()
        return {"ok": True, "port": port, "url": f"http://{host}:{port}/dashboard"}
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
    return {"module": "web_monitor.py", "running": _server is not None,
            "port": PORT_DEFAULT}


if __name__ == "__main__":
    import json
    print(json.dumps(start(), indent=2, ensure_ascii=False))
