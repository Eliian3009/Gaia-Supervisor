#!/usr/bin/env python3
"""
modules/chat_pwa.py — Génère une PWA dédiée au chat Qwen depuis iPhone.

Cette PWA est basée sur modules/mobile_app.py (V188) mais adaptée pour le chat :
- 인터페이스 optimisée pour le chat (messages, envoi, historique)
- Connexion à l'API chat (modules/chat_api.py)
- Trust=0 : aucun secret stocké, communication locale

Usage :
    python modules/chat_pwa.py --build
    python modules/chat_pwa.py --serve  # pour tester localement
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

# Import du module mobile_app pour réutiliser la structure
try:
    from modules.mobile_app import _index_html as _mobile_index, _manifest as _mobile_manifest
    from modules.mobile_app import _service_worker as _mobile_sw, _icon_svg as _mobile_icon
    MOBILE_APP_AVAILABLE = True
except ImportError:
    MOBILE_APP_AVAILABLE = False


def _chat_index_html(api_base: str = "http://127.0.0.1:8892") -> str:
    """Page HTML pour le chat Qwen — optimisée iPhone."""
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#0f1115">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="manifest.json">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<title>Qwen Chat — Gaia</title>
<style>
  :root {{
    --bg: #0f1115;
    --surface: #1a1d23;
    --text: #e6e6e6;
    --text-muted: #8a8f98;
    --primary: #c87840;
    --primary-hover: #e08a4f;
    --border: #2a2d35;
    --user-msg: #2a2d35;
    --ai-msg: #161a22;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }}

  /* Header */
  .header {{
    padding: 12px 16px;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 12px;
  }}

  .header h1 {{
    font-size: 16px;
    font-weight: 600;
    color: var(--primary);
  }}

  .status-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #7dd3c0;
    box-shadow: 0 0 8px rgba(125, 211, 192, 0.5);
  }}

  .status-dot.offline {{
    background: #f07a63;
    box-shadow: 0 0 8px rgba(240, 122, 99, 0.5);
  }}

  /* Zone de chat */
  .chat-container {{
    flex: 1;
    overflow-y: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}

  .message {{
    max-width: 85%;
    padding: 12px 16px;
    border-radius: 16px;
    line-height: 1.5;
    font-size: 15px;
    animation: fadeIn 0.3s ease;
  }}

  @keyframes fadeIn {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}

  .message.user {{
    align-self: flex-end;
    background: var(--user-msg);
    border-bottom-right-radius: 4px;
  }}

  .message.ai {{
    align-self: flex-start;
    background: var(--ai-msg);
    border-bottom-left-radius: 4px;
  }}

  .message .sender {{
    font-size: 11px;
    color: var(--text-muted);
    margin-bottom: 6px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}

  /* Barre de saisie */
  .input-area {{
    padding: 12px 16px;
    background: var(--surface);
    border-top: 1px solid var(--border);
    display: flex;
    gap: 8px;
  }}

  .input-area input {{
    flex: 1;
    padding: 12px 16px;
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 24px;
    color: var(--text);
    font-size: 15px;
    outline: none;
    transition: border-color 0.2s;
  }}

  .input-area input:focus {{
    border-color: var(--primary);
  }}

  .input-area button {{
    width: 44px;
    height: 44px;
    border: none;
    border-radius: 50%;
    background: var(--primary);
    color: white;
    font-size: 18px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: background 0.2s;
  }}

  .input-area button:hover {{
    background: var(--primary-hover);
  }}

  .input-area button:disabled {{
    background: var(--border);
    cursor: not-allowed;
  }}

  /* Chargement */
  .loading {{
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 0;
    color: var(--text-muted);
    font-size: 13px;
  }}

  .spinner {{
    width: 16px;
    height: 16px;
    border: 2px solid var(--border);
    border-top-color: var(--primary);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }}

  @keyframes spin {{
    to {{ transform: rotate(360deg); }}
  }}

  /* Scrollbar */
  ::-webkit-scrollbar {{
    width: 6px;
  }}

  ::-webkit-scrollbar-track {{
    background: transparent;
  }}

  ::-webkit-scrollbar-thumb {{
    background: var(--border);
    border-radius: 3px;
  }}
</style>
</head>
<body>
<div class="header">
  <div class="status-dot" id="statusDot"></div>
  <h1>Qwen 27B</h1>
  <span style="font-size: 12px; color: var(--text-muted);" id="modelName">Non connecté</span>
</div>

<div class="chat-container" id="chatContainer">
  <div style="text-align: center; color: var(--text-muted); padding: 40px 16px;">
    <p style="margin-bottom: 8px;">🤖 Assistant IA local</p>
    <p style="font-size: 13px;">Envoyez un message pour commencer la conversation avec Qwen 27B.</p>
  </div>
</div>

<form class="input-area" id="inputForm">
  <input type="text" id="messageInput" placeholder="Tapez votre message..." autocomplete="off" autocapitalize="off" autocomplete="off">
  <button type="submit" id="sendButton" disabled>➤</button>
</form>

<script>
// Configuration
const API = '{api_base}';
const MODEL = 'qwen3.8-27b-uncensored-gguf:q4_k_m';

// État
let messages = [];
let isLoading = false;
let ws = null;

// Éléments DOM
const chatContainer = document.getElementById('chatContainer');
const inputForm = document.getElementById('inputForm');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const statusDot = document.getElementById('statusDot');
const modelName = document.getElementById('modelName');

// Initialisation
document.addEventListener('DOMContentLoaded', init);

async function init() {{
  // Vérifier la connexion API
  await checkConnection();

  // Écouter les messages entrants
  messageInput.addEventListener('keydown', (e) => {{
    if (e.key === 'Enter' && !e.shiftKey) {{
      e.preventDefault();
      sendMessage();
    }}
  }});

  inputForm.addEventListener('submit', (e) => {{
    e.preventDefault();
    sendMessage();
  }});

  // Focus automatique
  setTimeout(() => messageInput.focus(), 500);
}}

async function checkConnection() {{
  try {{
    const res = await fetch(API + '/api/v1/health');
    const data = await res.json();
    if (data.ok) {{
      setOnline(true);
      modelName.textContent = '✅ Connecté';
      sendButton.disabled = false;
    }} else {{
      setOnline(false);
      modelName.textContent = '⚠️ Échec connexion';
    }}
  }} catch (e) {{
    setOnline(false);
    modelName.textContent = '❌ Hors ligne';
  }}
}}

function setOnline(online) {{
  statusDot.className = 'status-dot' + (online ? '' : ' offline');
}}

async function sendMessage() {{
  const text = messageInput.value.trim();
  if (!text || isLoading) return;

  // Ajouter message utilisateur
  addMessage('user', text);
  messageInput.value = '';
  messageInput.disabled = true;
  sendButton.disabled = true;
  isLoading = true;

  // Afficher chargement
  const loadingId = showLoading();

  try {{
    const res = await fetch(API + '/api/v1/chat', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{
        messages: [{{
          role: 'user',
          content: text
        }}],
        model: MODEL,
        stream: false
      }})
    }});

    const data = await res.json();

    // Retirer chargement
    removeLoading(loadingId);

    if (data.ok && data.response) {{
      addMessage('ai', data.response);
    }} else {{
      addMessage('ai', data.error || 'Erreur: réponse invalide');
    }}
  }} catch (e) {{
    removeLoading(loadingId);
    addMessage('ai', '❌ Erreur: ' + e.message);
  }} finally {{
    isLoading = false;
    messageInput.disabled = false;
    sendButton.disabled = false;
    messageInput.focus();
  }}
}}

function addMessage(role, content) {{
  const msgDiv = document.createElement('div');
  msgDiv.className = 'message ' + role;

  const senderName = role === 'user' ? 'Toi' : 'Qwen';
  const formattedContent = content.replace(/\n/g, '<br>');

  msgDiv.innerHTML = `
    <div class="sender">${{senderName}}</div>
    <div>${{formattedContent}}</div>
  `;

  chatContainer.appendChild(msgDiv);
  chatContainer.scrollTop = chatContainer.scrollHeight;
}}

let loadingCount = 0;

function showLoading() {{
  loadingCount++;
  const id = loadingCount;
  const div = document.createElement('div');
  div.className = 'loading';
  div.id = 'loading-' + id;
  div.innerHTML = '<div class="spinner"></div><span>Qwen réfléchit...</span>';
  chatContainer.appendChild(div);
  chatContainer.scrollTop = chatContainer.scrollHeight;
  return id;
}}

function removeLoading(id) {{
  const el = document.getElementById('loading-' + id);
  if (el) el.remove();
}}
</script>
</body>
</html>"""


def _chat_manifest() -> Dict[str, Any]:
    """Manifest PWA pour le chat Qwen."""
    return {
        "name": "Qwen Chat Gaia",
        "short_name": "Qwen",
        "description": "Chat avec Qwen 27B localement — Assistant IA personnel",
        "start_url": ".",
        "display": "standalone",
        "background_color": "#0f1115",
        "theme_color": "#0f1115",
        "orientation": "portrait-primary",
        "icons": [
            {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
        "permissions": [],
    }


def _chat_service_worker() -> str:
    """Service worker minimal pour la PWA chat."""
    return """// Gaia Qwen Chat PWA — Service Worker
const CACHE = 'qwen-chat-v1';

self.addEventListener('install', (e) => {
  e.waitUntil(self.skipWaiting());
});

self.addEventListener('activate', (e) => {
  e.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', (e) => {
  // Pas de cache agressive : on sert le réseau pour les données live
  e.respondWith(
    fetch(e.request)
      .catch(() => new Response('Hors ligne', { status: 503 }))
  );
});"""


def _chat_icon_svg() -> str:
    """Icône SVG pour la PWA Qwen."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#1a1d23"/>
      <stop offset="100%" style="stop-color:#0f1115"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="14" fill="url(#bg)" stroke="#c87840" stroke-width="1"/>
  <text x="50%" y="52%" font-size="32" text-anchor="middle" fill="#c87840" font-family="Arial">Q</text>
</svg>"""


def build_pwa(dest: str = None, api_base: str = "http://127.0.0.1:8892") -> Dict[str, Any]:
    """Génère les fichiers PWA pour le chat Qwen."""
    dest = Path(dest) if dest else Path.cwd() / "qwen_chat_pwa"
    dest.mkdir(parents=True, exist_ok=True)

    files = {
        "index.html": _chat_index_html(api_base),
        "manifest.json": json.dumps(_chat_manifest(), indent=2, ensure_ascii=False),
        "sw.js": _chat_service_worker(),
        "icon.svg": _chat_icon_svg(),
    }

    for filename, content in files.items():
        (dest / filename).write_text(content, encoding="utf-8")

    return {"ok": True, "path": str(dest), "files": list(files.keys())}


def serve_local(port=8893):
    """Serveur local pour tester la PWA."""
    import http.server
    import socketserver

    os.chdir(str(Path(__file__).parent.parent / "qwen_chat_pwa"))
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"Serveur PWA sur http://localhost:{port}")
        httpd.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Qwen Chat PWA Builder")
    parser.add_argument("--build", action="store_true", help="Générer les fichiers PWA")
    parser.add_argument("--serve", action="store_true", help="Servir la PWA localement")
    parser.add_argument("--port", type=int, default=8893, help="Port pour le serveur local")
    parser.add_argument("--api-base", type=str, default="http://127.0.0.1:8892", help="URL de l'API chat")
    args = parser.parse_args()

    if args.build:
        result = build_pwa(api_base=args.api_base)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.serve:
        print(f"Serveur PWA sur http://localhost:{args.port}")
        serve_local(args.port)
    else:
        print("Usage: python chat_pwa.py --build | --serve [--port 8893] [--api-base URL]")
