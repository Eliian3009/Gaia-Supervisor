"""modules/mobile_app.py — V188 : app mobile native (PWA).

Construit une Progressive Web App (PWA) autonome au-dessus de l'API
publique (V172) + dashboard (V186) : un bundle HTML/JS installable sur
mobile (écran d'accueil) sans dépendance externe.

  - build_pwa(dest)     : écrit index.html + manifest + service worker
  - status()            : état du build

Confidentialité (Trust=0) : l'app ne stocke AUCUN secret ; elle parle
à l'API sur le réseau privé (Tailscale) ou localhost. Le manifest déclare
un mode standalone, pas d'accès caméra/micro par défaut.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def _manifest() -> Dict[str, Any]:
    return {
        "name": "Gaia-Opal",
        "short_name": "Gaia",
        "description": "Assistant personnel local — monitoring & contrôle",
        "start_url": ".",
        "display": "standalone",
        "background_color": "#0f1115",
        "theme_color": "#0f1115",
        "icons": [
            {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"}
        ],
        "permissions": [],  # aucun accès sensible par défaut (Trust=0)
    }


def _index_html(api_base: str = "http://127.0.0.1:8891") -> str:
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0f1115">
<link rel="manifest" href="manifest.json">
<title>Gaia-Opal</title>
<style>
 body{{font-family:system-ui,Segoe UI,Arial;background:#0f1115;color:#e6e6e6;margin:0;padding:18px}}
 h1{{font-size:18px;margin:0 0 12px}}
 .card{{background:#161a22;border:1px solid #1e222b;border-radius:10px;padding:14px;margin-bottom:12px}}
 .score{{font-size:36px;font-weight:700;color:#3ad29f}}
 button{{background:#1f6feb;color:#fff;border:none;border-radius:8px;padding:10px 14px;font-size:14px;margin:4px}}
 button:active{{opacity:.8}}
 pre{{white-space:pre-wrap;font-size:12px;color:#8a8f98}}
</style></head>
<body>
 <h1>🛰️ Gaia-Opal</h1>
 <div class="card"><div class="score" id="score">—</div><div>score santé</div></div>
 <div class="card">
   <button onclick="refresh()">Actualiser</button>
   <pre id="out">appuyez sur Actualiser</pre>
 </div>
 <script>
  const API = '{api_base}/api/v1';
  async function refresh(){{
    try{{
      const r = await fetch(API+'/health');
      const d = await r.json();
      document.getElementById('score').textContent = d.score;
      document.getElementById('out').textContent = JSON.stringify(d.checks, null, 2);
    }}catch(e){{
      document.getElementById('out').textContent = 'hors ligne: '+e;
    }}
  }}
  refresh();
  setInterval(refresh, 15000);
 </script>
</body></html>"""


def _service_worker() -> str:
    return """// Gaia-Opal PWA service worker (cache minimal, lecture seule)
const CACHE='gaia-opal-v1';
self.addEventListener('install', e=>self.skipWaiting());
self.addEventListener('activate', e=>self.clients.claim());
self.addEventListener('fetch', e=>{
  // pas de mise en cache agressive : on sert le réseau (données live)
  e.respondWith(fetch(e.request).catch(()=>new Response('offline')));
});"""


def _icon_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="12" fill="#0f1115"/>
<text x="50%" y="54%" font-size="34" text-anchor="middle" fill="#3ad29f" font-family="Arial">🛰️</text>
</svg>"""


def build_pwa(dest: str | None = None, api_base: str = "http://127.0.0.1:8891") -> Dict[str, Any]:
    dest = Path(dest) if dest else (Path.cwd() / "mobile_app")
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "index.html").write_text(_index_html(api_base), encoding="utf-8")
    (dest / "manifest.json").write_text(json.dumps(_manifest(), indent=2, ensure_ascii=False), encoding="utf-8")
    (dest / "sw.js").write_text(_service_worker(), encoding="utf-8")
    (dest / "icon.svg").write_text(_icon_svg(), encoding="utf-8")
    return {"ok": True, "path": str(dest),
            "files": ["index.html", "manifest.json", "sw.js", "icon.svg"]}


def status() -> Dict[str, Any]:
    return {"module": "mobile_app.py", "pwa": True, "api_base": "http://127.0.0.1:8891"}


if __name__ == "__main__":
    import json
    print(json.dumps(build_pwa(), indent=2, ensure_ascii=False))
