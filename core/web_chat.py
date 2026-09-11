"""Surface 5 — chat navigateur Trust=0, opt-in GAIA_ALLOW_WEB=1, bind loopback.

Chemin réduit : pas de caméra, pas d'outils kernel, pas d'exposition 0.0.0.0.
`supervisor.py` reste le legacy (`GAIA_WEB_LEGACY=1`).
"""
from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

from core.gaia_common import err, ok, ollama_chat

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
CHAT_HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Gaia — chat</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #1a1210; color: #f3e6d8; margin: 0; }
    main { max-width: 42rem; margin: 0 auto; padding: 1.5rem; }
    h1 { font-size: 1.25rem; color: #c47a4a; }
    #log { min-height: 12rem; white-space: pre-wrap; background: #2a1c18; padding: 1rem; border-radius: 8px; }
    form { display: flex; gap: .5rem; margin-top: 1rem; }
    input { flex: 1; padding: .6rem; border-radius: 6px; border: 1px solid #5a3a2a; background: #241612; color: inherit; }
    button { padding: .6rem 1rem; background: #c47a4a; border: 0; border-radius: 6px; color: #1a1210; font-weight: 600; }
    .hint { color: #a89080; font-size: .85rem; }
  </style>
</head>
<body>
<main>
  <h1>Gaia — chat local</h1>
  <p class="hint">Trust=0 · bind loopback · chat seulement · opt-in GAIA_ALLOW_WEB=1</p>
  <div id="log"></div>
  <form id="f">
    <input id="m" name="message" autocomplete="off" placeholder="Écrire un message…"/>
    <button type="submit">Envoyer</button>
  </form>
</main>
<script>
const log = document.getElementById("log");
document.getElementById("f").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("m");
  const message = input.value.trim();
  if (!message) return;
  log.textContent += "Vous : " + message + "\\n";
  input.value = "";
  const r = await fetch("/api/chat", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({message})
  });
  const body = await r.json();
  if (body.ok) log.textContent += "Gaia : " + body.reply + "\\n";
  else log.textContent += "Erreur : " + (body.error || "échec") + "\\n";
});
</script>
</body>
</html>
"""


def resolve_bind_host(host: str | None) -> str:
    """Trust=0 : jamais 0.0.0.0 / IP LAN — loopback uniquement."""
    h = (host or "127.0.0.1").strip().lower()
    if h in LOOPBACK_HOSTS:
        return "127.0.0.1"
    return "127.0.0.1"


def web_allowed() -> bool:
    return os.environ.get("GAIA_ALLOW_WEB") == "1"


def create_app() -> FastAPI:
    app = FastAPI(title="Gaia web chat", docs_url=None, redoc_url=None)
    allowed = web_allowed()

    @app.get("/health")
    def health():
        if not allowed:
            return JSONResponse(
                err("GAIA_ALLOW_WEB requis", code="web_disabled"),
                status_code=403,
            )
        return ok(surface="chat", trust=0, bind="loopback")

    @app.get("/", response_class=HTMLResponse)
    def index():
        if not allowed:
            return HTMLResponse("GAIA_ALLOW_WEB=1 requis", status_code=403)
        return HTMLResponse(CHAT_HTML)

    @app.post("/api/chat")
    def api_chat(payload: dict[str, Any] | None = None):
        if not allowed:
            return JSONResponse(
                err("GAIA_ALLOW_WEB requis", code="web_disabled"),
                status_code=403,
            )
        payload = payload or {}
        message = str(payload.get("message") or payload.get("text") or "").strip()
        if not message:
            return err("message vide")
        reply = ollama_chat(
            [{"role": "user", "content": message}],
            fallback=False,
        )
        if not reply:
            return err("Ollama indisponible", code="ollama_down")
        return ok(reply=reply, surface="chat")

    return app


app = create_app()
