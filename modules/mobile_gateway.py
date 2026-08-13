"""modules/mobile_gateway.py — V149 : accès mobile (UI web légère).

Mini-serveur HTTP (stdlib, zéro dépendance) exposant un tableau de bord
mobile-friendly : état système, caméra (snapshot), présence, règles V148,
et commandes simples (recharge snapshot). Pensé pour Tailscale (iPhone).

Endpoints :
  GET /            -> page HTML légère (mobile)
  GET /api/status  -> JSON observabilité (core/observability)
  GET /api/snapshot -> snapshot caméra courant (frigate_bridge) ou 404
  POST /api/rule/:id/toggle -> active/désactive une règle V148

Sécurité Trust=0 :
  - Lecture seule par défaut (aucune mutation sans POST explicite).
  - Bind par défaut 127.0.0.1 (accessible via Tailscale si bind 0.0.0.0).
  - Jamais de credentials / secrets exposés.
"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

PORT_DEFAULT = 8787

_HTML = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gaia Mobile</title><style>
body{font-family:system-ui,sans-serif;background:#0c0a09;color:#e8e0d8;margin:0;padding:16px}
h1{font-size:20px;color:#c87840}.card{background:#141210;border:1px solid #2a2420;
border-radius:12px;padding:14px;margin-bottom:12px}
.big{font-size:30px;font-weight:700}.ok{color:#7dd3c0}.bad{color:#f07a63}
.btn{background:#c87840;color:#0c0a09;border:none;border-radius:8px;padding:8px 14px;font-size:14px}
.muted{color:#8a8078;font-size:12px}
</style></head><body>
<h1>🖥 Gaia — mobile</h1>
<div class="card"><div class="big" id="global">…</div>
<div class="muted" id="ts"></div></div>
<div class="card" id="peer"></div>
<div class="card" id="lat"></div>
<div class="card"><button class="btn" onclick="refresh()">↻ Rafraîchir</button></div>
<script>
async function refresh(){try{
 const r=await fetch('/api/status');const j=await r.json();
 const g=j.global||'?';
 document.getElementById('global').textContent='État: '+g.toUpperCase();
 document.getElementById('global').className='big '+(g==='nominal'?'ok':'bad');
 const p=j.peer||{};document.getElementById('peer').innerHTML=
   '<b>Nœud distant:</b> '+(p.state||'?')+' · '+(p.peer_target||'');
 const l=j.local||{};const lat=l.latencies||{};
 document.getElementById('lat').innerHTML='<b>Latences:</b> '+
   Object.entries(lat).map(([k,v])=>k+': '+(v>=0?v+'ms':'n/a')).join(' · ');
 document.getElementById('ts').textContent=new Date(j.ts*1000).toLocaleTimeString();
}catch(e){document.getElementById('global').textContent='Erreur: '+e}}
refresh();setInterval(refresh,5000);
</script></body></html>"""


class _Handler(BaseHTTPRequestHandler):
    server_state: Dict[str, Any] = {}

    def log_message(self, *a):
        pass  # silencieux

    def _json(self, data: dict, code: int = 200):
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = _HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/api/status":
            try:
                from core import observability
                self._json(observability.snapshot(include_peer=True))
            except Exception as exc:
                self._json({"ok": False, "error": str(exc)[:160]}, 500)
            return
        if self.path == "/api/snapshot":
            try:
                from modules.frigate_bridge import latest_snapshot
                r = latest_snapshot()
                if r.get("ok"):
                    self._json(r)
                else:
                    self._json({"ok": False, "error": r.get("error", "caméra indisponible")}, 404)
            except Exception as exc:
                self._json({"ok": False, "error": str(exc)[:160]}, 404)
            return
        self._json({"ok": False, "error": "route inconnue"}, 404)

    def do_POST(self):
        # toggle de règle V148 : /api/rule/<id>/toggle
        parts = self.path.strip("/").split("/")
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "rule" and parts[3] == "toggle":
            try:
                from core import automation_rules as ar
                rules = ar.list_rules()
                rid = parts[2]
                cur = next((r for r in rules if r["id"] == rid), None)
                if cur is None:
                    self._json({"ok": False, "error": "règle inconnue"}, 404)
                    return
                self._json(ar.set_active(rid, not cur.get("actif", True)))
            except Exception as exc:
                self._json({"ok": False, "error": str(exc)[:160]}, 500)
            return
        self._json({"ok": False, "error": "route inconnue"}, 404)


_server: Optional[ThreadingHTTPServer] = None
_thread: Optional[threading.Thread] = None


def start(port: int = PORT_DEFAULT, host: str = "127.0.0.1") -> Dict[str, Any]:
    """Démarre la passerelle mobile (idempotent). Retourne {ok, port, url}."""
    global _server, _thread
    if _server is not None:
        return {"ok": True, "already": True, "port": port, "url": f"http://{host}:{port}/"}
    try:
        _server = ThreadingHTTPServer((host, port), _Handler)
        _server.daemon_threads = True
        _thread = threading.Thread(target=_server.serve_forever,
                                   name="mobile-gateway", daemon=True)
        _thread.start()
        return {"ok": True, "port": port, "url": f"http://{host}:{port}/"}
    except Exception as exc:
        _server = None
        return {"ok": False, "error": f"démarrage : {exc}"}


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
        _server = None
        _thread = None
        return {"ok": True}
    return {"ok": True, "already_stopped": True}


def status() -> Dict[str, Any]:
    return {"module": "mobile_gateway.py", "running": _server is not None,
            "port": PORT_DEFAULT}


if __name__ == "__main__":
    import json
    r = start()
    print(json.dumps(r, indent=2, ensure_ascii=False))
    if r.get("ok"):
        print("CTRL+C pour arrêter")
        try:
            import time
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            stop()
