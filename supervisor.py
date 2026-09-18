"""
supervisor.py - Gaia-Supervisor (Milestone 1) — LEGACY WEB :8001

Serveur FastAPI local (MJPEG, etc.). DÉSACTIVÉ en usage normal.
Préférer Gaia-Opal : GaiaOpal.exe ou python gaia_opal.py
Escape dev : GAIA_ALLOW_WEB=1 python supervisor.py
"""
import bootstrap  # reorg: injecte core/ + modules/ dans sys.path (doit etre 1er)
import os
import sys

if __name__ == "__main__" and os.environ.get("GAIA_ALLOW_WEB") != "1":
    print(
        "supervisor.py (:8001) est désactivé.\n"
        "  → GaiaOpal.exe  ou  python gaia_opal.py\n"
        "  → Escape (dev): GAIA_ALLOW_WEB=1 python supervisor.py"
    )
    sys.exit(2)

import core.env_guard as env_guard  # M0: garde-fou cv2 4.9 / fuite PYTHONPATH (avant cv2)
env_guard.ensure_gaia_runtime()
import cv2
import time
import json
import base64
import subprocess
import threading
import asyncio  # Required for gen_mjpeg() coroutine
import numpy as np
import requests
from pathlib import Path
from fastapi import FastAPI, Response, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

import devices
import gaia_common as gc

# --- reconnaissance faciale (Phase 1, option A2 : OpenCV DNN faceNet) ---
# IMPORTANT: face_engine a besoin de opencv-contrib 4.9 (Caffe/Torch). Le serveur
# doit tourner dans le venv D:\Gaia\.venv (pas le venv Hermes cv2 5.0).
try:
    import face_engine as fe
    FACE_ENGINE_OK = True
except Exception as _fe:
    fe = None
    FACE_ENGINE_OK = False
    print(f"[WARN] face_engine indisponible: {_fe}")

# --- consolidation visages (capture -> compare base -> archive si deja stocke/non id) ---
try:
    import face_consolidate as fc
    FACE_CONS_OK = True
except Exception as _fc:
    fc = None
    FACE_CONS_OK = False
    print(f"[WARN] face_consolidate indisponible: {_fc}")

# --- voix (M3 : STT/TTS local) ---
try:
    import voice_engine as ve
    VOICE_OK = True
except Exception as _ve:
    ve = None
    VOICE_OK = False
    print(f"[WARN] voice_engine indisponible: {_ve}")

# --- agent quotidien (M4 : presence + agenda) ---
try:
    import daily_agent as da
    DAILY_OK = True
    _presence_tracker = da.PresenceTracker()  # instance globale persistante (debounce)
except Exception as _da:
    da = None
    DAILY_OK = False
    _presence_tracker = None
    print(f"[WARN] daily_agent indisponible: {_da}")

# --- memoire locale (M6 : rag_judge + JSON D:\Gaia\memory) ---
try:
    import memory_store as ms
    MEMORY_OK = True
except Exception as _ms:
    ms = None
    MEMORY_OK = False
    print(f"[WARN] memory_store indisponible: {_ms}")

# --- RAG documents (M8 : indexation PDF/texte local, rag_judge) ---
try:
    import rag_docs as rd
    RAG_OK = True
except Exception as _rd:
    rd = None
    RAG_OK = False
    print(f"[WARN] rag_docs indisponible: {_rd}")

# --- archive / apprentissage (M11 : coffre-fort des silos d'apprentissage) ---
try:
    import archive_manager as am
    ARCHIVE_OK = True
except Exception as _am:
    am = None
    ARCHIVE_OK = False
    print(f"[WARN] archive_manager indisponible: {_am}")

# --- detection materiel USB (M16 : nouveaux peripheriques + connexion) ---
try:
    import usb_watch as uw
    USB_OK = True
except Exception as _uw:
    uw = None
    USB_OK = False
    print(f"[WARN] usb_watch indisponible: {_uw}")

# --- peripheriques reseau locaux (wifi + bluetooth) : natif Windows, offline ---
try:
    import network_devices as nd
    NET_OK = True
except Exception as _nd:
    nd = None
    NET_OK = False
    print(f"[WARN] network_devices indisponible: {_nd}")

# --- M17 voix contextuelle / M18 apprentissage / M20 agenda intelligent ---
try:
    import contextual_voice as cv
    import learning_log as ll
    import smart_agenda as sa
    M17_20_OK = True
except Exception as _m:
    cv = ll = sa = None
    M17_20_OK = False
    print(f"[WARN] M17/M18/M20 indisponibles: {_m}")

# --- M23/M24/M25 stubs (offline, non implementes) ---
try:
    import future_stubs as fs
    FS_OK = True
except Exception as _fs:
    fs = None
    FS_OK = False
    print(f"[WARN] future_stubs indisponible: {_fs}")

# --- M5 domotique (offline-first, Home Assistant via REST si configure) ---
try:
    import domotic as dom
    DOM_OK = True
except Exception as _dom:
    dom = None
    DOM_OK = False
    print(f"[WARN] domotic indisponible: {_dom}")

# --- Synthese sante globale (agrege les sous-systemes existants) ---
try:
    import health_dash as HDASH
    HDASH_OK = True
except Exception as _hd:
    HDASH = None
    HDASH_OK = False
    print(f"[WARN] health_dash indisponible: {_hd}")

# --- M10 MCP Server/Client (optionnel — pip install mcp) ---
try:
    import mcp_server
    import mcp_client
    MCP_OK = bool(getattr(mcp_server, "MCP_AVAILABLE", True))
    if not MCP_OK:
        detail = getattr(mcp_server, "MCP_IMPORT_ERROR", "mcp package missing")
        print(f"[WARN] MCP optionnel indisponible ({detail}). pip install mcp — sinon ignore.")
except Exception as _mcp:
    mcp_server = mcp_client = None
    MCP_OK = False
    print(f"[WARN] MCP optionnel indisponible: {_mcp} — pip install mcp (sinon ignore)")

# --- M11 Télémétrie ---
try:
    import telemetry
    TELEMETRY_OK = True
except Exception as _tel:
    telemetry = None
    TELEMETRY_OK = False
    print(f"[WARN] telemetry indisponible: {_tel}")

# --- M12 Backup / Continuité ---
try:
    import backup
    BACKUP_OK = True
except Exception as _bk:
    backup = None
    BACKUP_OK = False
    print(f"[WARN] backup indisponible: {_bk}")

# --- M13 Multi-Profiles ---
try:
    import profiles
    PROFILES_OK = True
except Exception as _pf:
    profiles = None
    PROFILES_OK = False
    print(f"[WARN] profiles indisponible: {_pf}")

# --- M16/M17 Vision Avancée ---
try:
    import vision_engine
    VISION_ENGINE_OK = True
except Exception as _ve:
    vision_engine = None
    VISION_ENGINE_OK = False
    print(f"[WARN] vision_engine indisponible: {_ve}")

# --- M18 Narratif/Créatif ---
try:
    import creative
    CREATIVE_OK = True
except Exception as _cr:
    creative = None
    CREATIVE_OK = False
    print(f"[WARN] creative indisponible: {_cr}")

# --- M19 Prompts Contractuels ---
try:
    import prompt_contract
    PROMPT_CONTRACT_OK = True
except Exception as _pc:
    prompt_contract = None
    PROMPT_CONTRACT_OK = False
    print(f"[WARN] prompt_contract indisponible: {_pc}")

# --- M20 Autonomie Énergétique/Tokens ---
try:
    import energy_autonomy
    ENERGY_OK = True
except Exception as _en:
    energy_autonomy = None
    ENERGY_OK = False
    print(f"[WARN] energy_autonomy indisponible: {_en}")

# --- M14 Autonomie : boucle agent (Observer->Reason->Act->Verify) + auto-eval (Juge/Avocat/Evaluateur) ---
try:
    import agent_loop
    import auto_eval
    AUTONOMY_OK = True
except Exception as _aut:
    agent_loop = auto_eval = None
    AUTONOMY_OK = False
    print(f"[WARN] M14 autonomie indisponible: {_aut}")

# --- alertes proactives (M13 : regles locales) ---
try:
    import alerts as al
    ALERTS_OK = True
except Exception as _al:
    al = None
    ALERTS_OK = False
    print(f"[WARN] alerts indisponible: {_al}")

# --- presence proactive (M7 : detection presence + alertes ntfy) ---
try:
    import presence as pr
    PRESENCE_OK = True
except Exception as _pr:
    pr = None
    PRESENCE_OK = False
    print(f"[WARN] presence indisponible: {_pr}")

# --- skills pluggables (regles locales offline) ---
try:
    import skills as sk
    SKILLS_OK = True
except Exception as _sk:
    sk = None
    SKILLS_OK = False
    print(f"[WARN] skills indisponible: {_sk}")

# --- diagnostic materiel (M22 : sante) ---
try:
    import hardware_diag as hd
    HDIAG_OK = True
except Exception as _hd:
    hd = None
    HDIAG_OK = False
    print(f"[WARN] hardware_diag indisponible: {_hd}")

# --- helpers secu defensive (M21 : privacy/confidentialite) ---
try:
    import security_utils as su
    SU_OK = True
except Exception as _su:
    su = None
    SU_OK = False
    print(f"[WARN] security_utils indisponible: {_su}")

# --- historique conversationnel (M14 : persistant par identite) ---
try:
    import chat_history as ch
    CHAT_OK = True
except Exception as _ch:
    ch = None
    CHAT_OK = False
    print(f"[WARN] chat_history indisponible: {_ch}")

# --- RAG images (M19 : indexation photos via vision gemma4) ---
try:
    import image_rag as ir
    IMGRAG_OK = True
except Exception as _ir:
    ir = None
    IMGRAG_OK = False
    print(f"[WARN] image_rag indisponible: {_ir}")

# --- secu defensive (M9 : garde-fou path-traversal sur D:\Gaia) ---
try:
    import api_security as sec
    SECURITY_OK = True
except Exception as _sec:
    sec = None
    SECURITY_OK = False
    print(f"[WARN] api_security indisponible: {_sec}")

# --- messagerie (gestionnaire courriel local, chiffre, controle total) ---
try:
    import email_client as ec
    EMAIL_OK = True
except Exception as _em:
    ec = None
    EMAIL_OK = False
    print(f"[WARN] email_client indisponible: {_em}")

OLLAMA_BASE = gc.cfg("ollama_base", gc.OLLAMA_BASE_DEFAULT)  # NORME: unique source de config
OLLAMA_CHAT = f"{OLLAMA_BASE}/v1/chat/completions"  # NORME: derive de OLLAMA_BASE
# --- M3 : modeles LLM de reponse vocale (par ordre de preference, tous installes) ---
VOICE_LLM_MODELS = list(dict.fromkeys([
    gc.cfg("voice_model", gc.VOICE_MODEL_DEFAULT),
    gc.VOICE_MODEL_DEFAULT,
]))
VOICE_SYSTEM = ("Tu es Gaia, un compagnon local francophone et serviable. "
                "Reponds de facon concise et naturelle en francais.")
VOICE_MAX_TOKENS = 200
VISION_MODEL = "gemma4:12b"
BASE = os.path.dirname(os.path.abspath(__file__))
FFMPEG = os.path.join(BASE, "ffmpeg", "ffmpeg-8.1.2-essentials_build", "bin", "ffmpeg.exe")

# notifications push (iPhone/ntfy) - optionnel
try:
    import gaia_notify as gn
    GN_OK = True
except Exception as _gn:
    gn = None
    GN_OK = False
    print(f"[WARN] gaia_notify indisponible: {_gn}")

app = FastAPI(title="Gaia-Supervisor")
app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")

# --- Routes du noyau Gaia-OS (optionnelles) ---
try:
    from kernel.sysapi import get_sysapi
    _sysapi = get_sysapi()
    
    @app.get("/api/kernel/status")
    async def kernel_status():
        return _sysapi.status()
    
    @app.get("/api/kernel/services")
    async def kernel_services():
        return {"services": _sysapi.services_list()}
    
    @app.get("/api/kernel/service/{name}")
    async def kernel_service(name: str):
        return _sysapi.service_detail(name)
    
    @app.post("/api/kernel/service/{name}/start")
    async def kernel_service_start(name: str):
        return _sysapi.service_start(name)
    
    @app.post("/api/kernel/service/{name}/stop")
    async def kernel_service_stop(name: str):
        return _sysapi.service_stop(name)
    
    @app.post("/api/kernel/service/{name}/restart")
    async def kernel_service_restart(name: str):
        return _sysapi.service_restart(name)
    
    @app.get("/api/kernel/events")
    async def kernel_events(filter: str = None, limit: int = 20):
        return _sysapi.events(event_filter=filter, limit=limit)
    
    @app.post("/api/kernel/audit")
    async def kernel_audit(section: str = None):
        return _sysapi.run_audit(section)
    
    @app.post("/api/kernel/router")
    async def kernel_router(intent: str):
        return _sysapi.router_dispatch(intent)
    
    @app.get("/api/kernel/router/routes")
    async def kernel_router_routes():
        return _sysapi.router_routes()
    
    @app.post("/api/kernel/gaia/reason")
    async def kernel_gaia_reason(input: str = ""):
        return _sysapi.gaia_reason(input)
    
    @app.get("/api/kernel/gaia/status")
    async def kernel_gaia_status():
        return _sysapi.gaia_status()
    
    @app.post("/api/kernel/gaia/dispatch")
    async def kernel_gaia_dispatch(goal: str, node: str = None):
        return _sysapi.gaia_dispatch(goal, node)
    
    @app.get("/api/kernel/gaia/tasks")
    async def kernel_gaia_tasks():
        return _sysapi.gaia_tasks()
    
    @app.get("/api/kernel/nodes")
    async def kernel_nodes():
        return _sysapi.nodes_status()
    
    @app.get("/api/kernel/nodes/healthcheck")
    async def kernel_nodes_healthcheck():
        return _sysapi.nodes_healthcheck()
    
    @app.get("/api/kernel/tools")
    async def kernel_tools(query: str = "", category: str = ""):
        return _sysapi.tools_search(query, category or None)
    
    @app.post("/api/kernel/tools/call")
    async def kernel_tools_call(name: str = "", **kwargs):
        return _sysapi.tools_call(name, **kwargs)
    
    @app.get("/api/kernel/tools/status")
    async def kernel_tools_status():
        return _sysapi.tools_status()
except ImportError:
    pass  # kernel non disponible
except Exception:
    pass  # silencieux

# --- Routers modulaires (M6: decoupage supervisor.py) ---
from core.routers import faces_router, voice_router
app.include_router(faces_router)
app.include_router(voice_router)

# --- Securite API locale (P1) ---
# Si GAIA_API_TOKEN est defini (env), tout endpoint /api/* exige le header
# X-Gaia-Token. Desactive (Trust=0 local) si non configure. Mesh-safe.
API_TOKEN = os.environ.get("GAIA_API_TOKEN", "")
@app.middleware("http")
async def _api_token_guard(request: Request, call_next):
    if API_TOKEN and request.url.path.startswith("/api/"):
        if request.headers.get("X-Gaia-Token") != API_TOKEN:
            return JSONResponse(gc.err("token invalide"), status_code=401)
    return await call_next(request)

STATE = {
    "running": False,
    "cam_index": 0,
    "lock": threading.Lock(),
    "ffmpeg": None,        # subprocess FFmpeg (pipe MJPEG)
    "latest_jpg": None,    # derniere frame JPEG (bytes) pour le flux
    "quality": 60,
    "last_faces": [],      # [{name, bbox:(x,y,w,h), score}] derniere reco
    "motion": False,       # mouvement detecte sur la frame courante
    "recog_thread": None,  # thread de reconnaissance arriere-plan
    "presence_thread": None,  # M7: thread de presence proactive
    "capture_thread": None,  # M0: thread lecteur MJPEG (reconnexion auto)
    "capture_status": "stopped",  # M0: stopped|connecting|live|reconnect|error
    "listening": False,     # M3: ecoute vocale active
    "voice_thread": None,   # M3: thread d'ecoute micro
    "last_transcript": "",  # M3: dernier texte transcrit
    "last_reply": "",       # M3: derniere reponse de Gaia (affichee dans l'UI)
}


def _cleanup_children():
    """Tue les FFmpeg enfants au arret du serveur (pas de leak de processus)."""
    fproc = STATE.get("ffmpeg")
    if fproc is not None:
        try:
            fproc.terminate()
        except Exception:
            pass


import atexit
atexit.register(_cleanup_children)


# ---------------------------------------------------------------------------
# UI - THEME SOMBRE STYLE HERMES (mix retro terminal / moderne)
# ---------------------------------------------------------------------------
HTML = r"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>Gaia-Supervisor</title>
<style>
:root{--bg:#0d0d0f;--panel:#16161a;--panel2:#1d1d22;--line:#2a2a31;--amber:#ff8c1a;--amber2:#ffb347;--txt:#e8e6e1;--dim:#8a8780;text-shadow:0 0 1px rgba(255,140,26,.15)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-size:14px;line-height:1.5}
header{display:flex;align-items:center;justify-content:space-between;padding:14px 20px;border-bottom:1px solid var(--line);background:linear-gradient(180deg,#16161a,#0d0d0f)}
h1{font-size:18px;font-weight:600;letter-spacing:.5px;margin:0;color:var(--txt)}
h1 .acc{color:var(--amber)}
.clock{color:var(--dim);font-size:12px;font-variant-numeric:tabular-nums}
.small{color:var(--dim);font-size:12px}
.row{display:flex;gap:16px;flex-wrap:wrap;padding:18px 20px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;min-width:360px;flex:1}
h3{margin:0 0 12px;font-size:13px;font-weight:600;text-transform:uppercase;letter-spacing:1px;color:var(--amber2);border-bottom:1px solid var(--line);padding-bottom:8px}
button{background:var(--panel2);color:var(--txt);border:1px solid var(--line);padding:9px 16px;border-radius:8px;margin:4px 4px 4px 0;cursor:pointer;font:inherit;font-size:13px;transition:.15s}
button:hover{border-color:var(--amber);color:var(--amber)}
button.on{background:var(--amber);color:#0d0d0f;border-color:var(--amber);font-weight:600}
button.off{border-color:#e0533a;color:#e0533a}
button.off:hover{background:#e0533a;color:#fff}
button.ghost{background:transparent;color:var(--dim)}
button.ghost:hover{color:var(--amber);border-color:var(--line)}
select{background:var(--panel2);color:var(--txt);border:1px solid var(--line);padding:7px 10px;border-radius:8px;font:inherit;font-size:13px}
.videowrap{position:relative;border:1px solid var(--line);border-radius:10px;background:#000;overflow:hidden;margin-top:10px}
#feed{width:100%;display:block;min-height:300px;background:#000}
.overlay{position:absolute;top:8px;left:10px;font-size:12px;color:var(--amber2);text-shadow:0 0 6px #000;pointer-events:none;background:rgba(0,0,0,.4);padding:3px 8px;border-radius:6px}
.fps{position:absolute;top:8px;right:10px;font-size:12px;color:var(--amber2);text-shadow:0 0 6px #000;pointer-events:none;background:rgba(0,0,0,.4);padding:3px 8px;border-radius:6px;font-variant-numeric:tabular-nums}
.statbar{display:flex;gap:14px;align-items:center;margin:8px 0;flex-wrap:wrap}
.led{display:inline-block;width:9px;height:9px;border-radius:50%;background:#3a3a42;margin-right:6px;vertical-align:middle}
.led.on{background:var(--amber);box-shadow:0 0 8px var(--amber);animation:blink 1.3s infinite}
@keyframes blink{50%{opacity:.35}}
pre{white-space:pre-wrap;max-height:200px;overflow:auto;background:var(--panel2);padding:10px;border:1px solid var(--line);border-radius:8px;font-size:13px;color:var(--txt)}
.lst{font-size:13px;line-height:1.7;max-height:170px;overflow:auto}
.lst b{color:var(--amber2)}
.tag{display:inline-block;background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:1px 8px;margin:2px;font-size:11px;color:var(--dim)}
footer{border-top:1px solid var(--line);padding:10px 20px;color:var(--dim);font-size:12px}
.alert{color:#e0533a}
</style></head><body>
<header>
  <h1>▌GAIA<span class="acc">·</span>SUPERVISOR <span class="small">// local · offline · MJPEG</span></h1>
  <span class="clock" id="clock">--:--:--</span>
</header>
<div class="row">
  <div class="card">
    <h3>◉ Flux caméra (MJPEG live)</h3>
    <div class="statbar">
      <span><span class="led" id="led"></span><span id="stat" class="small">[ OFF ]</span></span>
      <span class="small">Source : <select id="camsel"></select></span>
      <span class="small">Qualité : <select id="qsel"><option value="50">50 (léger)</option><option value="60" selected>60</option><option value="75">75</option></select></span>
    </div>
    <div>
          <button id="btnOn" class="on" onclick="setRunning(true)">▶ DÉMARRER</button>
          <button id="btnOff" class="off" onclick="setRunning(false)">■ ARRÊTER</button>
          <button class="ghost" onclick="toggleFull()">⛶ PLEIN ÉCRAN</button>
          <button class="ghost" onclick="snapshot()">📸 SNAPSHOT</button>
          <button class="ghost" onclick="autoQuality()">🎚 QUALITÉ AUTO</button>
          <button class="ghost" onclick="recognize()">👤 RECONNAÎTRE</button>
          <button class="ghost" onclick="enrollFace()">👤 ENREGISTRER UN VISAGE</button>
          <button class="ghost" id="btnMic" onclick="toggleVoice()">🎤 PARLER</button>
        </div>
        <div class="videowrap" id="videowrap">
          <img id="feed" alt="flux caméra">
          <canvas id="faceOverlay" style="position:absolute;top:0;left:0;pointer-events:none;"></canvas>
          <div class="overlay" id="ovl">EN ATTENTE</div>
          <div class="fps" id="fps">-- fps</div>
          <div class="overlay" id="reco" style="top:auto;bottom:8px;left:10px;color:var(--amber);font-weight:600">RECO: --</div>
        </div>
    <div style="margin-top:10px">
      <button onclick="describe()">👁 DIS-MOI CE QUE TU VOIS (@vision)</button>
    </div>
    <pre id="desc">...</pre>
    <div style="margin-top:10px">
      <h4 style="color:var(--amber2);margin:8px 0 4px">🎤 Gaia écoute (M3)</h4>
      <pre id="transcript">... (clique PARLER puis parle)</pre>
    </div>
  </div>
  <div class="card">
    <h3>🧰 Gestionnaire de périphériques</h3>
    <h4 style="color:var(--amber2);margin:10px 0 4px">Caméras</h4><div id="cams" class="lst"></div>
    <h4 style="color:var(--amber2);margin:10px 0 4px">Micros <span class="small" id="micn"></span></h4><div id="mics" class="lst"></div>
    <h4 style="color:var(--amber2);margin:10px 0 4px">Enceintes <span class="small" id="spkn"></span></h4><div id="spk" class="lst"></div>
    <div style="margin-top:10px">
      <button class="ghost" onclick="refresh()">🔄 RAFRAÎCHIR</button>
      <span class="small">Micro :</span> <select id="micact"></select>
      <span class="small">Enceinte :</span> <select id="spkact"></select>
    </div>
  </div>
</div>
<footer>Gaia-Supervisor v1.1 · 100% local · aucune donnée externe · <span id="footstat">prêt</span></footer>
<script>
let fpsCount=0, fpsVal=0, lastTs=0, imgLoaded=0;
function tickClock(){ const d=new Date(); document.getElementById('clock').textContent=d.toLocaleTimeString('fr-FR'); }
setInterval(tickClock,1000); tickClock();
const feed=document.getElementById('feed');
feed.onload=()=>{ imgLoaded++; const now=performance.now(); if(lastTs){ const dt=now-lastTs; if(dt>0) fpsVal=Math.round(1000/dt);} lastTs=now; document.getElementById('fps').textContent=fpsVal+' fps'; };
async function refresh(){
  const d=await (await fetch('/api/devices')).json();
  document.getElementById('cams').innerHTML=(d.cameras||[]).map(c=>'<b>•</b> '+c.name+' <span class="tag">#'+c.index+'</span>').join('')||'⚠️ aucune caméra détectée';
  const sel=document.getElementById('camsel'); sel.innerHTML='';
  (d.cameras||[]).forEach(c=>{const o=document.createElement('option');o.value=c.index;o.text=c.name+' (#'+c.index+')';sel.appendChild(o);});
  const a=d.audio||{};
  document.getElementById('micn').textContent='('+(a.mics||[]).length+')';
  document.getElementById('spkn').textContent='('+(a.speakers||[]).length+')';
  document.getElementById('mics').innerHTML=(a.mics||[]).map(m=>'<b>•</b> '+m.name+' <span class="tag">#'+m.index+'</span>').join('')||'aucun';
  document.getElementById('spk').innerHTML=(a.speakers||[]).map(s=>'<b>•</b> '+s.name+' <span class="tag">#'+s.index+'</span>').join('')||'aucune';
  const ma=document.getElementById('micact'); ma.innerHTML=''; (a.mics||[]).forEach(m=>{const o=document.createElement('option');o.value=m.index;o.text=m.name;ma.appendChild(o);});
  const sa=document.getElementById('spkact'); sa.innerHTML=''; (a.speakers||[]).forEach(s=>{const o=document.createElement('option');o.value=s.index;o.text=s.name;sa.appendChild(o);});
}
let streamOn=false;
async function setRunning(on){
  await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({running:on,cam_index:+document.getElementById('camsel').value,quality:+document.getElementById('qsel').value})});
  await syncState();  // reflete l'ETAT REEL du serveur, pas juste le clic
}
async function syncState(){
  try{
    const s=await (await fetch('/api/status')).json();
    streamOn=s.running;
    document.getElementById('stat').textContent = s.running ? '[ ON ]' : '[ OFF ]';
    document.getElementById('led').className = s.running ? 'led on' : 'led';
    document.getElementById('ovl').textContent = s.running ? 'LIVE' : 'EN ATTENTE';
    document.getElementById('footstat').textContent = s.running ? 'flux actif' : 'prêt';
    if(s.running){ startStream(); } else { feed.removeAttribute('src'); }
  }catch(e){ /* serveur injoignable : on laisse l'UI en etat neutre */ }
}
function startStream(){
  // <img> + cache-buster : l'img recharge chaque frame MJPEG (rendu fiable)
  feed.src='/video_feed?'+Date.now();
}
function toggleFull(){
  const w=document.getElementById('videowrap');
  if(!document.fullscreenElement){ w.requestFullscreen&&w.requestFullscreen(); }
  else { document.exitFullscreen&&document.exitFullscreen(); }
}
async function snapshot(){
  try{
    const r=await fetch('/video_feed',{cache:'no-store'});
    const reader=r.body.getReader(); let buf=new Uint8Array(0); let acc='';
    while(true){
      const {done,value}=await reader.read();
      if(done) break;
      const nb=new Uint8Array(buf.length+value.length); nb.set(buf); nb.set(value,buf.length); buf=nb;
      acc+=new TextDecoder().decode(value,{stream:true});
      const he=acc.indexOf('\r\n\r\n');
      if(he!==-1){
        const after=acc.slice(he+4);
        const soi=after.indexOf('\xff\xd8'), eoi=after.indexOf('\xff\xd9');
        if(soi!==-1 && eoi!==-1){
          const start=he+4+soi, end=he+4+eoi+2;
          const jpg=buf.slice(start,end);
          const url=URL.createObjectURL(new Blob([jpg],{type:'image/jpeg'}));
          const a=document.createElement('a'); a.href=url; a.download='gaia-'+Date.now()+'.jpg'; a.click();
          URL.revokeObjectURL(url); reader.cancel();
          document.getElementById('footstat').textContent='snapshot ok';
          break;
        }
      }
    }
  }catch(e){ document.getElementById('footstat').textContent='snapshot err'; }
}
async function autoQuality(){
  document.getElementById('footstat').textContent='qualité auto...';
  const t0=performance.now(); const r=await fetch('/video_feed',{cache:'no-store'});
  const reader=r.body.getReader(); let bytes=0; const tEnd=performance.now()+2000;
  while(performance.now()<tEnd){ const {done,value}=await reader.read(); if(done)break; bytes+=value.length; }
  reader.cancel();
  const kbps=bytes*8/2/1000;
  let q=60; if(kbps<3000) q=75; else if(kbps>12000) q=50;
  document.getElementById('qsel').value=q;
  document.getElementById('footstat').textContent='qualité auto -> '+q+' (~'+Math.round(kbps)+' kbps)';
}
async function describe(){
  document.getElementById('desc').textContent='...analyse en cours...';
  const r=await (await fetch('/api/describe',{method:'POST'})).json();
  document.getElementById('desc').textContent=r.reply||r.error||'(vide)';
}
async function recognize(){
  document.getElementById('reco').textContent='RECO: analyse...';
  const r=await (await fetch('/api/recognize',{method:'POST'})).json();
  if(r.error){ document.getElementById('reco').textContent='RECO: '+r.error; return; }
  const names=r.faces.map(f=>f.name+' ('+f.score+')').join(', ')||'aucun visage';
  document.getElementById('reco').textContent='RECO: '+names;
}
async function enrollFace(){
  const btn=document.querySelector('button[onclick="enrollFace()"]');
  const orig=btn.textContent;
  btn.textContent='⏳ ENREGISTREMENT...'; btn.disabled=true;
  try{
    const r=await (await fetch('/api/faces/register_name',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:'Utilisateur'})})).json();
    if(r.error){ document.getElementById('reco').textContent='RECO: '+r.error; }
    else { document.getElementById('reco').textContent='RECO: ✅ '+r.registered+' ('+r.score+')'; }
  }catch(e){ document.getElementById('reco').textContent='RECO: err '+e; }
  finally{ btn.textContent=orig; btn.disabled=false; }
}
async function pollFaces(){
  try{
    const r=await (await fetch('/api/faces')).json();
    const names=r.faces.map(f=>f.name+' ('+f.score+')').join(', ')||'--';
    document.getElementById('reco').textContent='RECO: '+names+(r.motion?' · 🏃':'');
    // Dessiner overlay bboxes sur le canvas
    drawFaceOverlay(r.faces);
  }catch(e){}
}
function drawFaceOverlay(faces){
  const feed=document.getElementById('feed');
  const canvas=document.getElementById('faceOverlay');
  if(!feed.width || !feed.height || faces.length===0){ canvas.width=1; canvas.height=1; return; }
  canvas.width=feed.clientWidth;
  canvas.height=feed.clientHeight;
  const ctx=canvas.getContext('2d');
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const scaleX=canvas.width/feed.naturalWidth;
  const scaleY=canvas.height/feed.naturalHeight;
  ctx.strokeStyle='#ff8c1a';
  ctx.lineWidth=2;
  ctx.font='12px monospace';
  ctx.fillStyle='#ff8c1a';
  faces.forEach(f=>{
    if(!f.bbox) return;
    const [x,y,w,h]=f.bbox;
    const X=x*scaleX, Y=y*scaleY, W=w*scaleX, H=h*scaleY;
    ctx.strokeRect(X,Y,W,H);
    ctx.fillText(f.name+' ('+f.score+')', X, Y>12?Y-4:Y+H+14);
  });
}
setInterval(pollFaces,1500);
async function toggleVoice(){
  const btn=document.getElementById('btnMic');
  const r=await (await fetch('/api/voice/transcript')).json();
  if(r.listening){
    await fetch('/api/voice/stop',{method:'POST'});
    btn.classList.remove('on'); btn.textContent='🎤 PARLER';
  } else {
    await fetch('/api/voice/start',{method:'POST'});
    btn.classList.add('on'); btn.textContent='🎤 ÉCOUTE...';
    document.getElementById('transcript').textContent='... (parle, Gaia t\'écoute)';
  }
}
async function pollTranscript(){
  try{
    const r=await (await fetch('/api/voice/transcript')).json();
    const t=r.transcript||'...';
    const g=r.reply||'';
    let html='<b style="color:var(--amber2)">Toi:</b> '+escapeHtml(t);
    if(g) html+='\n<b style="color:var(--amber)">Gaia:</b> '+escapeHtml(g);
    document.getElementById('transcript').textContent=html;
  }catch(e){}
}
function escapeHtml(s){ return (s||'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])); }
setInterval(pollTranscript,2000);
refresh();
syncState();  // synchronise l'UI avec l'etat REEL du serveur au chargement
setInterval(refresh,8000);
</script></body></html>"""


# ---------------------------------------------------------------------------
# FLUX MJPEG (FFmpeg dshow -> pipe stdout -> thread lit les frames)
# ---------------------------------------------------------------------------
def start_ffmpeg_mjpeg(cam_name, quality):
    """Lance FFmpeg qui capture la camera (dshow) et sort du MJPEG sur stdout."""
    q = {50: 5, 60: 7, 75: 9}.get(quality, 7)  # -q:v (MJPEG) : plus haut = plus leger
    cmd = [
        FFMPEG, "-y", "-loglevel", "error",
        "-f", "dshow", "-rtbufsize", "64M", "-i", f"video={cam_name}",
        "-an", "-f", "mjpeg", "-q:v", str(q), "-r", "20", "-",
    ]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=-1)


def mjpeg_reader(fproc=None):
    """Thread : lit le flux MJPEG et le stocke. Reconnexion AUTO si FFmpeg meurt
    (M0 robustesse) : si le pipe se ferme (EOF), on relance FFmpeg tant que
    STATE['running'] (max 5 tentatives, backoff). latest_jpg repasse None
    pendant la coupure (comme avant) pour ne pas servir de frame figee.
    Si 'fproc' est fourni (par le watchdog), on lit ce process existant au
    premier tour sans en relancer un nouveau."""
    import devices  # local : evite import au top si non dispo
    buf = b""
    retries = 0
    max_retries = 5
    while True:
        with STATE["lock"]:
            if not STATE["running"]:
                break
            cam_name = camera_friendly_name(devices.list_cameras(), STATE["cam_index"])
            quality = STATE["quality"]
        if fproc is None or fproc.poll() is not None:
            fproc = start_ffmpeg_mjpeg(cam_name, quality)
            with STATE["lock"]:
                STATE["ffmpeg"] = fproc
                STATE["capture_status"] = "connecting"
            print(f"[capture] FFmpeg demarre (essai {retries + 1}) cam={cam_name}")
        buf = b""
        while True:
            chunk = fproc.stdout.read(4096)
            if not chunk:
                break  # EOF -> FFmpeg est mort ou camera deconnectee
            buf += chunk
            # decoupe sur le delimiteur JPEG (SOI .. EOI)
            # on cherche l'EOI APRES le SOI courant (pas dans tout le buffer)
            start = buf.find(b"\xff\xd8")
            while start != -1:
                end = buf.find(b"\xff\xd9", start + 2)
                if end == -1:
                    break  # frame pas encore complete -> on attend la suite
                jpg = buf[start:end + 2]
                with STATE["lock"]:
                    STATE["latest_jpg"] = jpg
                    STATE["capture_status"] = "live"
                buf = buf[end + 2:]
                start = buf.find(b"\xff\xd8")
            # garde-fou : evite l'emballement memoire O(n^2) si flux corrompu
            if len(buf) > 8_000_000:
                soi = buf.rfind(b"\xff\xd8")
                buf = buf[soi:] if soi != -1 else b""
        # FFmpeg EOF -> nettoyage
        try:
            fproc.terminate()
        except Exception:
            pass
        with STATE["lock"]:
            if not STATE["running"]:
                break
            STATE["latest_jpg"] = None  # plus de frame fraiche pendant la coupure
            STATE["capture_status"] = "reconnect"
        print("[capture] pipe FFmpeg ferme -> tentative reconnexion auto")
        retries += 1
        if retries > max_retries:
            with STATE["lock"]:
                STATE["capture_status"] = "error"
            print("[capture] reconnexion auto abandonnee (max tentatives)")
            break
        # backoff progressif INTERROMPABLE : on check running toutes les 0.2s
        # pour sortir immediatement si /api/run(running:false) est appele
        backoff = min(2.0 * retries, 10.0)
        tb = 0.0
        while tb < backoff:
            with STATE["lock"]:
                if not STATE["running"]:
                    break
            time.sleep(0.2)
            tb += 0.2
    with STATE["lock"]:
        STATE["capture_status"] = "stopped"


def _ffmpeg_watchdog():
    """Thread surveillant : si FFmpeg meurt pendant que running=True, le relance.
    Evite l'indisponibilite du flux si la camera coupe / FFmpeg crashe.
    """
    import time
    last_restart = 0.0
    while True:
        time.sleep(1.0)
        with STATE["lock"]:
            running = STATE["running"]
            fproc = STATE["ffmpeg"]
            cam_index = STATE["cam_index"]
            quality = STATE["quality"]
        if not running or fproc is None:
            continue
        # FFmpeg encore vivant ?
        if fproc.poll() is None:
            continue
        # mort -> on log et on relance (avec backoff minimal 5s pour eviter boucle serree)
        now = time.time()
        if now - last_restart < 5.0:
            time.sleep(0.5)
            continue
        last_restart = now
        print(f"[watchdog] FFmpeg termine (code={fproc.returncode}), relance auto...")
        cams = devices.list_cameras()
        if not any(c["index"] == cam_index for c in cams):
            print(f"[watchdog] camera #{cam_index} plus dispo, arret watchdog")
            with STATE["lock"]:
                STATE["running"] = False
                STATE["ffmpeg"] = None
            break
        cam_name = camera_friendly_name(cams, cam_index)
        new_proc = start_ffmpeg_mjpeg(cam_name, quality)
        t = threading.Thread(target=mjpeg_reader, args=(new_proc,), daemon=True)
        t.start()
        with STATE["lock"]:
            STATE["ffmpeg"] = new_proc
        print("[watchdog] FFmpeg relance, reader redemarre")


def camera_friendly_name(cams, index):
    """Nom dshow de la camera #index a partir d'une liste deja chargee (pas de reopen)."""
    for c in cams:
        if c["index"] == index:
            return c["name"]
    return cams[0]["name"] if cams else "UVC HD Camera"


# ---------------------------------------------------------------------------
# RECONNAISSANCE ARRIERE-PLAN (Phase 1)
#   - tourne tant que le flux est actif
#   - detecte le mouvement (diff de frames)
#   - si mouvement : detecte les visages (face_engine) -> identifie -> sauvegarde
# ---------------------------------------------------------------------------
def recognition_loop():
    """Thread : analyse continue de la frame MJPEG pour mouvement + visages."""
    import cv2
    prev = None
    last_reco = 0.0  # throttle : ne re-reconnaît pas à chaque frame
    while True:
        # arret propre demande par /api/run(running:false) -> on sort
        if STATE.get("_reco_stop"):
            with STATE["lock"]:
                STATE["_reco_stop"] = False
            break
        with STATE["lock"]:
            running = STATE["running"]
            jpg = STATE["latest_jpg"]
        if not running or jpg is None or fe is None:
            time.sleep(0.3)
            continue
        frame = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
        if frame is None:
            time.sleep(0.1)
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, (320, 180))
        motion = False
        if prev is not None:
            diff = cv2.absdiff(prev, gray)
            motion = float(diff.mean()) > 5.0  # seuil de mouvement (ajustable)
        prev = gray
        with STATE["lock"]:
            STATE["motion"] = motion
        # reconnaissance seulement si mouvement ET throttle 1.5s
        now = time.time()
        if motion and (now - last_reco > 1.5):
            last_reco = now
            try:
                eng = fe.get_engine()
                faces = eng.detect_faces_robust(
                    lambda: _frame_for_reco(), n=5, min_presence=2)
                result = []
                for f in faces:
                    name, score = eng.identify(f["embedding"])
                    result.append({"name": name, "bbox": f["bbox"], "score": round(score, 2)})
                    # sauvegarde les inconnus pour archivage
                    if name.startswith("inconnu"):
                        eng.save_unknown(frame, name)
                with STATE["lock"]:
                    STATE["last_faces"] = result
                # M4 : presence (entrees/sorties) - hook try/except, hors lock
                # reco_done=motion : si pas de mouvement, on ne declare pas
                # "absent" a tort (R2). Le greet TTS passe par daily_agent.tts_say
                # (queue serilisee) -> hors chemin critique (R1).
                if DAILY_OK and da is not None and _presence_tracker is not None:
                    try:
                        _presence_tracker.update(result, reco_done=motion)
                    except Exception as _pe:
                        print(f"[presence] erreur: {_pe}")
            except Exception:
                pass
        time.sleep(0.3)


def _frame_for_reco():
    """Provider pour detect_faces_robust : lit la frame fraiche du flux MJPEG
    a chaque appel. Skip les frames trop sombres (webcam UVC renvoie du noir
    par intermittences) pour ne pas polluer la detection robuste."""
    with STATE["lock"]:
        jpg = STATE["latest_jpg"]
    if jpg is None:
        return None
    import cv2
    frame = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return None
    # filtre luminance : on ignore les frames quasi-noires (< 25)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if float(gray.mean()) < 25.0:
        return None
    return frame


def _latest_frame_bgr():
    """Provider pour scan_loop (presence) : renvoie la derniere frame BGR
    sans filtre luminance (la presence utilise son propre seuil)."""
    with STATE["lock"]:
        jpg = STATE["latest_jpg"]
    if jpg is None:
        return None
    import cv2
    import numpy as np
    return cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)


def start_recognition_thread():
    """Demarre le thread de reconnaissance si pas deja actif."""
    if STATE["recog_thread"] is None or not STATE["recog_thread"].is_alive():
        t = threading.Thread(target=recognition_loop, daemon=True)
        t.start()
        STATE["recog_thread"] = t


def start_presence_thread():
    """Demarre le thread de presence proactive (M7) si pas deja actif."""
    if PRESENCE_OK and pr is not None:
        if STATE.get("presence_thread") is None or not STATE["presence_thread"].is_alive():
            # frame_provider et engine requis par scan_loop
            t = threading.Thread(
                target=pr.scan_loop,
                args=(lambda: _latest_frame_bgr(), fe.get_engine() if fe else None),
                daemon=True
            )
            t.start()
            STATE["presence_thread"] = t
            print("[M7] Thread presence proactive demarre (scan_loop)")


# ---------------------------------------------------------------------------
# M3 - ECOUTE VOCALE (STT local, pipeline micro -> Ollama -> TTS)
# ---------------------------------------------------------------------------
def sanitize_voice(text, max_len=2000):
    """Trust=0 : borne la longueur et nettoie la transcription avant envoi Ollama.
    Note : le texte part en role:'user' (jamais 'system'), sans eval/exec/shell ->
    pas d'elevation d'instruction possible. On borne juste pour eviter le
    token-overflow/DoS et on strip les espaces/blancs.
    """
    if not text:
        return ""
    t = " ".join(str(text).split())  # normalise espaces/newlines
    return t.strip()[:max_len]


def voice_respond(text):
    """Prend une transcription (deja sanitisée), interroge Ollama (fallback de
    modeles) et renvoie la reponse de Gaia. Factorise le loop micro ET l'endpoint
    de test (verification sans micro)."""
    clean = sanitize_voice(text)
    if not clean:
        return ""
    reply = ""
    for model in VOICE_LLM_MODELS:
        try:
            r = requests.post(OLLAMA_CHAT, json={
                "model": model,
                "messages": [
                    {"role": "system", "content": VOICE_SYSTEM},
                    {"role": "user", "content": clean},
                ],
                "max_tokens": VOICE_MAX_TOKENS,
            }, timeout=120)
            if r.status_code != 200 or "choices" not in r.json():
                continue  # modele indisponible -> fallback suivant
            reply = r.json()["choices"][0]["message"].get("content", "")
            if reply and reply.strip():
                print(f"[voice] LLM: {model} -> {len(reply)} car.")
                break
        except Exception as e:
            print(f"[voice] erreur LLM {model}: {e}")
            continue
    if not reply:
        reply = "(aucun modele LLM disponible)"
    # ajuste la voix si retour type "parle plus lent" -> message confirme (N'ecrase
    # PAS la reponse LLM : on le prepend pour que l'utilisateur entende les deux)
    fb = ve.apply_feedback(text)
    if fb:
        reply = fb + " " + reply
    return reply


def voice_listen_loop():
    """Thread : capture le micro, transcrit (faster-whisper), envoie a Ollama,
    lit la reponse (Piper TTS). Boucle tant que STATE['listening']=True."""
    import sounddevice as sd
    import soundfile as sf
    import tempfile
    import requests
    sr = 16000
    block = 1.0  # secondes par bloc
    with sd.InputStream(samplerate=sr, channels=1, dtype="int16") as stream:
        while True:
            with STATE["lock"]:
                if not STATE["listening"]:
                    break
            data = stream.read(int(sr * block))[0]
            # on accumule ~3s puis on transcrit (simple VAD : seuil d'energie)
            rms = float((data.astype(float) ** 2).mean()) ** 0.5
            if rms < 200:  # silence
                continue
            # capture d'un segment de ~3s
            frames = [data]
            for _ in range(2):
                d = stream.read(int(sr * block))[0]
                frames.append(d)
            audio = np.concatenate(frames)
            # bug #1 : NamedTemporaryFile(delete=False) au lieu de mktemp() (TOCTOU)
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                tmp = tf.name
            sf.write(tmp, audio, sr)
            try:
                text = ve.transcribe(tmp)
                if not text.strip():
                    continue
                with STATE["lock"]:
                    STATE["last_transcript"] = text
                reply = voice_respond(text)
                with STATE["lock"]:
                    STATE["last_reply"] = reply  # bug corrige: ecrit sous lock
                ve.speak(reply)
            except Exception as e:
                print(f"[voice] erreur segment: {e}")
            finally:
                # bug #2 : nettoyage garantit meme si speak/transcribe plante
                try:
                    os.remove(tmp)
                except Exception:
                    pass


def start_voice_thread():
    # guard anti-double ouverture du micro (clic double sur le bouton)
    if STATE["voice_thread"] is not None and STATE["voice_thread"].is_alive():
        return
    if STATE["voice_thread"] is None or not STATE["voice_thread"].is_alive():
        with STATE["lock"]:
            STATE["listening"] = True
        t = threading.Thread(target=voice_listen_loop, daemon=True)
        t.start()
        STATE["voice_thread"] = t


def stop_voice_thread():
    with STATE["lock"]:
        STATE["listening"] = False





# ---------------------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------------------

UI_CONFIG_DIR = os.path.join(str(gc.GAIA_BASE), "config")
UI_CONFIG_FILE = os.path.join(UI_CONFIG_DIR, "ui.json")

DEFAULT_UI = {
    "theme": "dark",          # dark | light
    "accent": "#ff8c1e",      # couleur d'accent (orange Gaia par defaut)
    "density": "comfortable", # comfortable | compact
    "panels": {               # panneaux affichables/masquables (aligne avec index.html)
        "video": True,
        "devices": True,
        "memory": True,
        "agenda": True,
        "presence": True,
        "security": True,
        "domotic": True,
        "rag": True,
    },
    "font_scale": 1.0,        # echelle typo globale
}


def _ui_load():
    try:
        if _os.path.exists(UI_CONFIG_FILE):
            with open(UI_CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            merged = dict(DEFAULT_UI)
            merged.update(data)
            merged["panels"] = {**DEFAULT_UI["panels"], **data.get("panels", {})}
            return merged
    except Exception:
        pass
    return dict(DEFAULT_UI)


def _ui_save(cfg):
    try:
        _os.makedirs(UI_CONFIG_DIR, exist_ok=True)
        tmp = UI_CONFIG_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        _os.replace(tmp, UI_CONFIG_FILE)
    except Exception:
        pass
    return cfg


@app.get("/api/ui")
def api_ui_get():
    """Renvoi la config UI personnalisee (persistee sur D:\\Gaia\\config\\ui.json)."""
    return JSONResponse(_ui_load())


@app.post("/api/ui")
def api_ui_post(payload: dict):
    """Sauvegarde la config UI. Fusionne avec les defauts, clamp les valeurs."""
    cur = _ui_load()
    if isinstance(payload.get("theme"), str) and payload["theme"] in ("dark", "light"):
        cur["theme"] = payload["theme"]
    if isinstance(payload.get("accent"), str) and payload["accent"].startswith("#"):
        cur["accent"] = payload["accent"][:9]
    if isinstance(payload.get("density"), str) and payload["density"] in ("comfortable", "compact"):
        cur["density"] = payload["density"]
    try:
        fs = float(payload.get("font_scale", cur["font_scale"]))
        cur["font_scale"] = max(0.8, min(1.4, fs))
    except (TypeError, ValueError):
        pass
    if isinstance(payload.get("panels"), dict):
        for k in DEFAULT_UI["panels"]:
            if k in payload["panels"]:
                cur["panels"][k] = bool(payload["panels"][k])
    _ui_save(cur)
    return JSONResponse(cur)


@app.get("/", response_class=HTMLResponse)
def index():
    try:
        with open(_os.path.join(BASE, "static", "index.html"), "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    except Exception:
        return HTML


@app.get("/video_feed")
def video_feed(request: Request):
    return StreamingResponse(gen_mjpeg(request), media_type="multipart/x-mixed-replace; boundary=frame")


async def gen_mjpeg(request: Request):
    """Generateur MJPEG : sert la derniere frame en multipart/x-mixed-replace.
    S'arrete proprement si le client se deconnecte (evite la fuite de generateurs).

    `?single=1` : renvoie UNIQUEMENT une frame puis ferme - utilise par l'UI native
    (panel camera / snapshot) qui veut une image JPEG isolee, PAS le flux multipart.
    """
    boundary = b"frame"
    single = request.query_params.get("single") == "1"
    while True:
        if await request.is_disconnected():
            return
        with STATE["lock"]:
            jpg = STATE["latest_jpg"]
            running = STATE["running"]
        if not running or jpg is None:
            if single:
                await asyncio.sleep(0.2)
                return
            time.sleep(0.1)
            continue
        if single:
            yield jpg  # une seule frame brute JPEG, puis fermeture
            return
        yield (b"--" + boundary + b"\r\n"
               b"Content-Type: image/jpeg\r\n"
               b"Content-Length: " + str(len(jpg)).encode() + b"\r\n\r\n" + jpg + b"\r\n")
        time.sleep(0.05)


# ---------------------------------------------------------------------------
# CAMERA / DEVICES - routes utilitaires (consommées par le frontend Opal)
# ---------------------------------------------------------------------------
@app.get("/api/devices")
def api_devices():
    """Liste les cameras disponibles (dshow) + micros."""
    try:
        import devices as _dev
        cams = _dev.list_cameras()
    except Exception as e:
        cams = []
        print(f"[api_devices] erreur list_cameras: {e}")
    try:
        import sounddevice as sd
        mics = [{"index": i, "name": d.get("name")} for i, d in enumerate(sd.query_devices()) if d.get("max_input_channels", 0) > 0]
    except Exception:
        mics = []
    return JSONResponse({"cameras": cams, "micros": mics})


@app.get("/api/camera/status")
def api_camera_status():
    """Etat du flux camera (mirroir /api/status mais focus camera)."""
    with STATE["lock"]:
        return JSONResponse({
            "running": STATE["running"],
            "cam_index": STATE["cam_index"],
            "capture_status": STATE.get("capture_status", "stopped"),
            "face_engine_ok": FACE_ENGINE_OK,
        })


@app.post("/api/run")
def api_run(payload: dict):
    running = bool(payload.get("running", False))
    cam_index = int(payload.get("cam_index", 0))
    quality = int(payload.get("quality", 60))
    with STATE["lock"]:
        # stop complet et propre (FFmpeg + thread lecteur + reco)
        if STATE["ffmpeg"] is not None:
            try:
                STATE["ffmpeg"].terminate()
            except Exception:
                pass
            STATE["ffmpeg"] = None
        # on arrete aussi le thread de reco s'il tourne (evite l'empilement)
        rt = STATE.get("recog_thread")
        if rt is not None and rt.is_alive():
            STATE["_reco_stop"] = True
        # M0: le reader sort de lui-meme quand running=False (pas de kill brutal)
        STATE["capture_thread"] = None
        STATE["latest_jpg"] = None
        STATE["running"] = False
        STATE["quality"] = quality
        STATE["capture_status"] = "stopped"
    if running:
        cams = devices.list_cameras()
        if not any(c["index"] == cam_index for c in cams):
            return JSONResponse({"running": False, "error": f"camera #{cam_index} introuvable"})
        with STATE["lock"]:
            STATE["cam_index"] = cam_index
            STATE["quality"] = quality
            STATE["running"] = True
            STATE["_reco_stop"] = False
        start_recognition_thread()  # Phase 1: thread de reco arriere-plan
        start_presence_thread()     # M7: thread presence proactive (scan_loop)
        import threading
        t = threading.Thread(target=mjpeg_reader, daemon=True)
        t.start()
        STATE["capture_thread"] = t
        # demarrer le watchdog FFmpeg (si pas deja lance)
        if STATE.get("_watchdog_thread") is None or not STATE["_watchdog_thread"].is_alive():
            w = threading.Thread(target=_ffmpeg_watchdog, daemon=True)
            w.start()
            with STATE["lock"]:
                STATE["_watchdog_thread"] = w
        print(f"[api_run] camera #{cam_index} demarree, attente 1ere frame (max 8s)...")
        t0 = time.time()
        ok = False
        while time.time() - t0 < 8:
            with STATE["lock"]:
                if STATE["latest_jpg"] is not None:
                    ok = True
                    break
            time.sleep(0.1)
        print(f"[api_run] demarrage {'OK' if ok else 'ECHEC'} ({time.time()-t0:.2f}s)")
        if not ok:
                    # echec de demarrage : on stop proprement (le reader verra running=False)
                    with STATE["lock"]:
                        STATE["running"] = False
                        STATE["capture_status"] = "error"
                        fproc = STATE.get("ffmpeg")
                    if fproc is not None:
                        try:
                            fproc.terminate()
                        except Exception:
                            pass
                    return JSONResponse({"running": False, "error": "FFmpeg n'a pas produit de frame (camera accessible ?)"})
    return JSONResponse({"running": STATE["running"], "cam_index": cam_index})


@app.get("/api/status")
def api_status():
    """Etat REEL du serveur (utilise pour synchroniser l'UI au chargement)."""
    try:
        import gaia_mesh as mesh_mod
        mesh = {"mini_pc": bool(mesh_mod.Mesh().best_node())} if True else {}
    except Exception:
        mesh = {}
    with STATE["lock"]:
        return JSONResponse({
            "running": STATE["running"],
            "cam_index": STATE["cam_index"],
            "capture_status": STATE.get("capture_status", "stopped"),
            "listening": STATE.get("listening", False),
            "face_engine_ok": FACE_ENGINE_OK,
            "voice_ok": VOICE_OK,
            "model": gc.cfg("chat_model"),
            "ollama_base": OLLAMA_BASE,
            "mesh": mesh,
        })


@app.get("/api/presence/status")
def api_presence_status():
    """M7 : état de présence (qui est présent, dernier vu). Côté Mini-PC (presence.py)."""
    try:
        import presence as pres_mod
        return JSONResponse(gc.ok(**pres_mod.get_status()))
    except Exception as e:
        return JSONResponse(gc.err(f"presence: {e}", code="presence"))


@app.post("/api/describe")
def api_describe():
    with STATE["lock"]:
        running = STATE["running"]
        latest_jpg = STATE["latest_jpg"]
    if not running:
        return JSONResponse({"error": "camera inactive — demarre d'abord"})
    if not latest_jpg:
        return JSONResponse({"error": "aucune frame disponible (attends 1s apres demarrage)"})
    # on reutilise la frame MJPEG deja capturee (pas de 2e ouverture de la camera
    # qui conflicterait avec FFmpeg)
    b64 = base64.b64encode(latest_jpg).decode()
    # prompt qui force la VISION (pas de decodage base64)
    body = {
        "model": VISION_MODEL,
        "messages": [
            {"role": "system", "content": "Tu es un systeme de supervision par camera. Regarde l'image jointe (photo camera de surveillance) et decris en 2-3 phrases ce que tu vois, en francais. Ne t'occupe pas du format technique de l'image."},
            {"role": "user", "content": [
                {"type": "text", "text": "Decris brievement ce que tu vois dans cette image de surveillance."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
            ]},
        ],
        "max_tokens": 250,
    }
    try:
        r = requests.post(OLLAMA_CHAT, json=body, timeout=180)
        r.raise_for_status()
        msg = r.json()["choices"][0]["message"]
        reply = msg.get("content") or msg.get("reasoning") or ""
        if not reply.strip():
            reply = "(reponse vide du modele)"
        return JSONResponse({"reply": reply})
    except Exception as e:
        return JSONResponse({"error": f"Ollama ({VISION_MODEL}) : {e}"})


# NOTE: les routes /api/faces, /api/register et /api/faces/register_name sont
# definies dans core/routers/faces.py (faces_router, inclus en ligne 433).
# On ne les duplique pas ici (evite conflit de route + import circulaire).


# ---------------------------------------------------------------------------
# M3 - ROUTES VOIX
# ---------------------------------------------------------------------------
@app.post("/api/voice/start")
def api_voice_start():
    if not VOICE_OK or ve is None:
        return JSONResponse({"error": "voice_engine indisponible"})
    start_voice_thread()
    return JSONResponse({"listening": True})


@app.post("/api/voice/stop")
def api_voice_stop():
    stop_voice_thread()
    return JSONResponse({"listening": False})


@app.get("/api/voice/transcript")
def api_voice_transcript():
    with STATE["lock"]:
        return JSONResponse({"transcript": STATE["last_transcript"],
                             "reply": STATE["last_reply"],
                             "listening": STATE["listening"]})


@app.post("/api/voice/test")
def api_voice_test(payload: dict):
    """Endpoint dev : simule un tour complet micro->Ollama->TTS sans micro.
    Prend 'text', le passe dans voice_respond (LLM + feedback), lit la reponse
    (TTS) et la stocke dans STATE. Permet la verification ad-hoc du pipeline."""
    if not VOICE_OK or ve is None:
        return JSONResponse({"error": "voice_engine indisponible"})
    text = payload.get("text", "")
    if not text:
        return JSONResponse({"error": "texte vide"})
    reply = voice_respond(text)
    with STATE["lock"]:
        STATE["last_transcript"] = text
        STATE["last_reply"] = reply
    path = ve.speak(reply)
    return JSONResponse({"transcript": text, "reply": reply, "spoken": path is not None})


@app.post("/api/speak")
def api_speak(payload: dict):
    if not VOICE_OK or ve is None:
        return JSONResponse({"error": "voice_engine indisponible"})
    text = payload.get("text", "")
    if not text:
        return JSONResponse({"error": "texte vide"})
    path = ve.speak(text)
    return JSONResponse({"spoken": path is not None})


# ---------------------------------------------------------------------------
# M4 - ROUTES AGENT QUOTIDIEN (agenda + accompagnateur)
# ---------------------------------------------------------------------------
@app.get("/api/agenda")
def api_agenda_get():
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible"})
    return JSONResponse({"agenda": da.agenda_list()})


@app.post("/api/agenda")
def api_agenda_post(payload: dict):
    """Ajoute une entree agenda. Payload: {texte, heure?, categorie?, priorite?}."""
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible"})
    texte = payload.get("texte", "")
    heure = payload.get("heure")
    categorie = payload.get("categorie", "perso")
    try:
        priorite = int(payload.get("priorite", 2))
    except Exception:
        priorite = 2
    item = da.agenda_add(texte, heure, categorie, priorite)
    if item is None:
        return JSONResponse({"error": "texte vide ou invalide (heure HH:MM)"}, status_code=400)
    return JSONResponse({"item": item})


@app.post("/api/agenda/del")
def api_agenda_del(payload: dict):
    """Supprime une entree. Payload: {id}."""
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible"})
    item_id = payload.get("id")
    if item_id is None:
        return JSONResponse({"error": "id requis"}, status_code=400)
    ok = da.agenda_del(item_id)
    return JSONResponse({"ok": bool(ok)})


@app.post("/api/agenda/toggle")
def api_agenda_toggle(payload: dict):
    """Bascule fait/non-fait. Payload: {id}."""
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible"})
    item_id = payload.get("id")
    if item_id is None:
        return JSONResponse({"error": "id requis"}, status_code=400)
    res = da.agenda_toggle(item_id)
    return JSONResponse({"ok": True, "item": res} if isinstance(res, dict) else {"ok": bool(res)})


@app.post("/api/agenda/update")
def api_agenda_update(payload: dict):
    """Met a jour texte/heure/categorie/priorite. Payload: {id, texte?, heure?, categorie?, priorite?}."""
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible"})
    item_id = payload.get("id")
    if item_id is None:
        return JSONResponse({"error": "id requis"}, status_code=400)
    res = da.agenda_update(item_id, payload.get("texte"), payload.get("heure"),
                           payload.get("categorie"), payload.get("priorite"))
    return JSONResponse({"ok": True, "item": res} if isinstance(res, dict) else {"ok": bool(res)})


@app.post("/api/agent/test")
def api_agent_test(payload: dict):
    """Endpoint dev : consigne -> LLM (M3) via voice_respond (trust=0, role user).
    Prend 'consigne', lit la reponse (TTS) et la stocke dans STATE."""
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible"})
    consigne = payload.get("consigne", "")
    if not consigne:
        return JSONResponse({"error": "consigne vide"})
    reply = da.ask_agent(consigne)
    with STATE["lock"]:
        STATE["last_transcript"] = consigne
        STATE["last_reply"] = reply
    path = ve.speak(reply) if (VOICE_OK and ve is not None) else None
    return JSONResponse({"consigne": consigne, "reply": reply, "spoken": path is not None})


# ---------------------------------------------------------------------------
# M6 - ROUTES MEMOIRE LOCALE (rag_judge + JSON D:\Gaia\memory)
# ---------------------------------------------------------------------------
@app.post("/api/memory/remember")
def api_memory_remember(payload: dict):
    """Stocke un souvenir. Payload: {texte, category?, weight?, sujet?}.
    'sujet' lie le souvenir a une identite (pont memory <-> faces, M11).
    category horde (def 'note'), weight clamp [0.1,5.0]. Retourne l'entree."""
    if not MEMORY_OK or ms is None:
        return JSONResponse({"error": "memory_store indisponible"})
    texte = payload.get("texte", "")
    if not texte or not str(texte).strip():
        return JSONResponse({"error": "texte vide"}, status_code=400)
    category = payload.get("category", "note")
    sujet = payload.get("sujet")
    try:
        weight = float(payload.get("weight", 1.0))
    except (TypeError, ValueError):
        weight = 1.0
    item = ms.remember(str(texte), category=str(category), weight=weight, sujet=sujet)
    return JSONResponse({"item": item})


@app.get("/api/memory/recall")
def api_memory_recall(q: str = "", top_k: int = 3):
    """Rappelle les 'top_k' souvenirs les plus pertinents pour 'q'.
    Score = rag_judge(chunk) * weight (sans LLM)."""
    if not MEMORY_OK or ms is None:
        return JSONResponse({"error": "memory_store indisponible"})
    try:
        k = max(1, min(10, int(top_k)))
    except (TypeError, ValueError):
        k = 3
    items = ms.recall(q or "", top_k=k)
    return JSONResponse({"query": q, "memories": items})


@app.get("/api/memory/list")
def api_memory_list():
    """Liste brute de tous les souvenirs (debug/UI)."""
    if not MEMORY_OK or ms is None:
        return JSONResponse({"error": "memory_store indisponible"})
    return JSONResponse({"memories": ms.memory_list()})


@app.post("/api/memory/reinforce")
def api_memory_reinforce(payload: dict):
    """Remonte le poids d'un souvenir (retour positif). Payload: {id, delta?}."""
    if not MEMORY_OK or ms is None:
        return JSONResponse({"error": "memory_store indisponible"})
    mem_id = payload.get("id")
    if mem_id is None:
        return JSONResponse({"error": "id manquant"}, status_code=400)
    try:
        delta = float(payload.get("delta", 0.15))
    except (TypeError, ValueError):
        delta = 0.15
    item = ms.reinforce(int(mem_id), delta=delta)
    if item is None:
        return JSONResponse({"error": "id introuvable"}, status_code=404)
    return JSONResponse({"item": item})


# ---------------------------------------------------------------------------
# M9 - ROUTE SECRU DEFENSIVE (garde-fou path-traversal sur D:\Gaia)
# ---------------------------------------------------------------------------
@app.get("/api/secure/path")
def api_secure_path(path: str = ""):
    """Vérifie qu'un chemin calculé reste sous GAIA_BASE (M9, préparatif).
    Retourne {safe: bool, resolved?} sans jamais servir le fichier.
    Sert de contrat pour tout futur endpoint servant un fichier utilisateur."""
    if not SECURITY_OK or sec is None:
        return JSONResponse({"error": "api_security indisponible"})
    resolved = sec.resolve_gaia_file(path)
    safe = resolved is not None and sec.is_gaia_path(resolved)
    return JSONResponse({"path": path, "safe": bool(safe),
                         "resolved": resolved if safe else None})


# ---------------------------------------------------------------------------
# M7 - ROUTE PRESENCE (journal d'entrees/sorties, Labo)
# ---------------------------------------------------------------------------
@app.get("/api/presence")
def api_presence(limit: int = 50):
    """Renvoie les 'limit' derniers evenements de presence (M7).
    Lit D:\\Gaia\\logs\\presence.jsonl (ecrit par daily_agent.PresenceTracker)."""
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible", "events": []})
    path = getattr(da, "PRESENCE_LOG", None)
    events = []
    try:
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        events.append(json.loads(line))
                    except Exception:
                        pass
    except Exception:
        pass
    events = events[-max(1, min(200, int(limit))):]
    return JSONResponse({"events": events, "file": path})


# ---------------------------------------------------------------------------
# M8 - ROUTES RAG DOCUMENTS (indexation PDF/texte local, Labo)
# ---------------------------------------------------------------------------
@app.get("/api/rag/info")
def api_rag_info():
    """Etat de l'index RAG (nb chunks, date maj, dossier source)."""
    if not RAG_OK or rd is None:
        return JSONResponse({"error": "rag_docs indisponible"})
    return JSONResponse(rd.index_info())


@app.post("/api/rag/index")
def api_rag_index():
    """Reindexe D:\\Gaia\\docs (PDF + texte). Couteux si beaucoup de fichiers."""
    if not RAG_OK or rd is None:
        return JSONResponse({"error": "rag_docs indisponible"})
    try:
        n = rd.index_docs()
        return JSONResponse({"ok": True, "chunks": n})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/rag/query")
def api_rag_query(q: str = "", top_k: int = 5):
    """Requete les chunks pertinents pour 'q' (score = similarite * qualite)."""
    if not RAG_OK or rd is None:
        return JSONResponse({"error": "rag_docs indisponible"})
    try:
        k = max(1, min(20, int(top_k)))
    except (TypeError, ValueError):
        k = 5
    results = rd.query(q or "", top_k=k)
    return JSONResponse({"query": q, "results": results})


# ---------------------------------------------------------------------------
# M11 - ROUTES ARCHIVE / APPRENTISSAGE (coffre-fort des silos)
# ---------------------------------------------------------------------------
@app.post("/api/archive/snapshot")
def api_archive_snapshot(payload: dict = None):
    """Snapshot des silos d'apprentissage (faces/memory/logs) vers D:\\Gaia\\archive.
    Payload optionnel: {tag?}. Retourne le resume manifest."""
    if not ARCHIVE_OK or am is None:
        return JSONResponse({"error": "archive_manager indisponible"})
    tag = (payload or {}).get("tag", "")
    try:
        m = am.snapshot(tag=str(tag))
        return JSONResponse({"ok": True, "count": m.get("count"), "ts": m.get("ts"), "dest": m.get("dest")})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/archive/list")
def api_archive_list():
    """Liste les snapshots dispo."""
    if not ARCHIVE_OK or am is None:
        return JSONResponse({"error": "archive_manager indisponible"})
    return JSONResponse({"snapshots": am.list_snapshots()})


@app.get("/api/archive/verify")
def api_archive_verify(name: str = ""):
    """Verifie l'integrite d'un snapshot (recalcule les hash SHA256)."""
    if not ARCHIVE_OK or am is None:
        return JSONResponse({"error": "archive_manager indisponible"})
    if not name:
        return JSONResponse({"error": "name manquant"}, status_code=400)
    return JSONResponse(am.verify_snapshot(name))


# ---------------------------------------------------------------------------
# M16 - ROUTES DETECTION MATERIEL USB (nouveaux peripheriques + connexion)
# ---------------------------------------------------------------------------
@app.get("/api/usb/scan")
def api_usb_scan():
    """Scan des cameras USB connectees (PnP + index OpenCV ouverts)."""
    if not USB_OK or uw is None:
        return JSONResponse({"error": "usb_watch indisponible"})
    return JSONResponse(uw.scan())


@app.post("/api/usb/watch")
def api_usb_watch():
    """Detecte les ajouts/retraits vs le dernier etat sauvegarde.
    Sauvegarde le nouvel etat. Retourne {added, removed, unchanged}."""
    if not USB_OK or uw is None:
        return JSONResponse({"error": "usb_watch indisponible"})
    prev = uw.load_state()
    diff = uw.detect_changes(prev)
    uw.save_state(diff.get("current", {}))
    return JSONResponse({"added": diff["added"], "removed": diff["removed"],
                         "unchanged": diff["unchanged"]})


# ---------------------------------------------------------------------------
# PERIPHERIQUES RESEAU LOCAUX : wifi (netsh) + bluetooth (PowerShell natif)
# ---------------------------------------------------------------------------
@app.get("/api/network/scan")
def api_network_scan():
    """Liste les réseaux Wi-Fi visibles et les périphériques Bluetooth présents."""
    if not NET_OK or nd is None:
        return JSONResponse({"error": "network_devices indisponible"})
    return JSONResponse(nd.scan())


@app.post("/api/network/intrusion")
def api_network_intrusion():
    """Scan INTRUSIF : appareils connectes vs whitelist de confiance.
    Retourne les inconnus (intrus potentiels). Notifie si intrus detecte."""
    if not NET_OK or nd is None:
        return JSONResponse(gc.err("network_devices indisponible"))
    d = nd.intrusions()
    if GN_OK and gn is not None:
        try:
            n = (d.get("unknown_count") or 0) if isinstance(d, dict) else 0
            if n > 0:
                gn.notify("⚠ Intrusion réseau", f"{n} appareil(s) inconnu(s) détecté(s)", priority="high")
        except Exception:
            pass
    return JSONResponse(d)


@app.post("/api/network/known")
async def api_network_mark_known(request: Request):
    """Ajoute un MAC a la whitelist de confiance (action user uniquement)."""
    if not NET_OK or nd is None:
        return JSONResponse({"error": "network_devices indisponible"})
    data = await request.json()
    return JSONResponse(nd.mark_known(data.get("mac", "")))


@app.get("/api/network/wifi/status")
def api_network_wifi_status():
    """Etat de la connexion WiFi (SSID, signal, etat)."""
    if not NET_OK or nd is None:
        return JSONResponse({"error": "network_devices indisponible"})
    return JSONResponse(nd.wifi_status())


@app.post("/api/network/wifi/connect")
async def api_network_wifi_connect(request: Request):
    """Connecte au SSID (profil Windows deja connu). SSID valide par regex."""
    if not NET_OK or nd is None:
        return JSONResponse({"error": "network_devices indisponible"})
    data = await request.json()
    return JSONResponse(nd.wifi_connect(data.get("ssid", "")))


@app.post("/api/network/wifi/disconnect")
def api_network_wifi_disconnect():
    """Deconnecte la carte WiFi."""
    if not NET_OK or nd is None:
        return JSONResponse({"error": "network_devices indisponible"})
    return JSONResponse(nd.wifi_disconnect())


@app.post("/api/network/identify")
async def api_network_identify(request: Request):
    """Interroge un appareil (IP) : hostname + MAC + fabricant (OUI local)."""
    if not NET_OK or nd is None:
        return JSONResponse({"error": "network_devices indisponible"})
    data = await request.json()
    return JSONResponse(nd.identify_device(data.get("ip", "")))


# ---------------------------------------------------------------------------
# M17 VOIX CONTEXTUELLE / M18 APPRENTISSAGE / M20 AGENDA INTELLIGENT
# ---------------------------------------------------------------------------
@app.get("/api/voice/context")
def api_voice_context(identity: str = None, known: bool = False, hour: int = None):
    """Formule de salutation contextuelle (identite + moment)."""
    if not M17_20_OK or cv is None:
        return JSONResponse({"error": "M17 indisponible"})
    return JSONResponse(cv.speak_greeting(identity=identity, known=known, hour=hour))


@app.post("/api/learn/feedback")
async def api_learn_feedback(request: Request):
    """Enregistre un retour utilisateur comme signal d'apprentissage (M18)."""
    if not M17_20_OK or ll is None:
        return JSONResponse({"error": "M18 indisponible"})
    data = await request.json()
    return JSONResponse(ll.record_feedback(data.get("text", ""), kind=data.get("kind")))


@app.get("/api/agenda/smart")
def api_agenda_smart():
    """Etat intelligent agenda : prochain RDV, conflits, dus (M20)."""
    if not M17_20_OK or sa is None:
        return JSONResponse({"error": "M20 indisponible"})
    return JSONResponse(sa.overview())


@app.post("/api/agenda/smart")
async def api_agenda_smart_add(request: Request):
    """Ajoute un RDV + renvoie l'overview (M20)."""
    if not M17_20_OK or sa is None:
        return JSONResponse({"error": "M20 indisponible"})
    data = await request.json()
    return JSONResponse(sa.suggest_slot(data.get("texte", ""), heure=data.get("heure")))


@app.get("/api/future/stubs")
def api_future_stubs():
    """M23/M24/M25 : stubs offline (non implementes)."""
    if not FS_OK or fs is None:
        return JSONResponse({"error": "future_stubs indisponible"})
    return JSONResponse(fs.info())


# ---------------------------------------------------------------------------
# M5 DOMOTIQUE (offline-first, HA via REST si configure)
# ---------------------------------------------------------------------------
@app.get("/api/domotic/devices")
def api_domotic_devices():
    """Liste les appareils domotiques (cache local offline)."""
    if not DOM_OK or dom is None:
        return JSONResponse({"error": "domotic indisponible"})
    return JSONResponse(dom.list_devices())


@app.post("/api/domotic/toggle")
async def api_domotic_toggle(request: Request):
    """Bascule/definit l'etat d'un appareil (entity_id valide par regex)."""
    if not DOM_OK or dom is None:
        return JSONResponse({"error": "domotic indisponible"})
    data = await request.json()
    eid = data.get("entity_id", "")
    return JSONResponse(dom.toggle(eid, state=data.get("state")))


# ---------------------------------------------------------------------------
# SYNTHESE SANTE GLOBALE (agrege sous-systemes)
# ---------------------------------------------------------------------------
@app.get("/api/status/full")
def api_status_full():
    """Tableau de bord unique : etat de tous les sous-systemes Gaia."""
    if not HDASH_OK or HDASH is None:
        return JSONResponse(gc.err("health_dash indisponible"))
    try:
        return JSONResponse(gc.ok(**HDASH.snapshot()))
    except Exception as e:
        return JSONResponse(gc.err(str(e)[:160]))



@app.post("/api/faces/consolidate")
def api_faces_consolidate():
    """Prend une photo via la webcam, compare a la base, archive si deja stocke
    mais non identifie (score entre SEUIL_ARCHIVE et COS_MATCH).
    Retourne le resultat de consolidation (match / proche=archive / nouveau)."""
    if not FACE_CONS_OK or fc is None:
        return JSONResponse({"error": "face_consolidate indisponible"})
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        ok = False
        frame = None
        for _ in range(20):
            ok, frame = cap.read()
            if ok and frame is not None:
                break
        cap.release()
        if not ok or frame is None:
            return JSONResponse({"error": "impossible de capturer depuis la webcam"}, status_code=500)
        res = fc.consolidate_from_frame(frame)
        return JSONResponse(res)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/faces/archive")
def api_faces_archive():
    """Liste les captures archivees (visages proches deja representes en base)."""
    if not FACE_CONS_OK or fc is None:
        return JSONResponse({"error": "face_consolidate indisponible"})
    return JSONResponse({"archive": fc.list_archive()})


# ---------------------------------------------------------------------------
# M13 - ROUTES ALERTES PROACTIVES
# ---------------------------------------------------------------------------
@app.get("/api/alerts/rules")
def api_alerts_rules():
    """Liste les regles d'alerte actives."""
    if not ALERTS_OK or al is None:
        return JSONResponse({"error": "alerts indisponible"})
    return JSONResponse({"rules": al.load_rules()})


@app.post("/api/alerts/rules")
def api_alerts_rules_set(payload: dict):
    """Active/desactive une regle. Payload: {type, enabled}."""
    if not ALERTS_OK or al is None:
        return JSONResponse({"error": "alerts indisponible"})
    t = payload.get("type")
    if not t:
        return JSONResponse({"error": "type manquant"}, status_code=400)
    rules = al.load_rules()
    for r in rules:
        if r["type"] == t:
            r["enabled"] = bool(payload.get("enabled", r.get("enabled")))
    al.save_rules(rules)
    return JSONResponse({"ok": True, "rules": rules})


@app.get("/api/alerts/list")
def api_alerts_list(limit: int = 50):
    """Liste les alertes declenchees."""
    if not ALERTS_OK or al is None:
        return JSONResponse({"error": "alerts indisponible"})
    return JSONResponse({"alerts": al.list_alerts(limit)})


@app.post("/api/alerts/evaluate")
def api_alerts_evaluate(payload: dict = None):
    """Evalue les regles sur un etat fourni (presence/recognition/usb).
    Payload: {presence_events?, last_recognition?, usb_added?}."""
    if not ALERTS_OK or al is None:
        return JSONResponse({"error": "alerts indisponible"})
    p = payload or {}
    created = al.evaluate(
        presence_events=p.get("presence_events"),
        last_recognition=p.get("last_recognition"),
        usb_added=p.get("usb_added"),
    )
    return JSONResponse({"created": created, "total": len(al.list_alerts())})


# ---------------------------------------------------------------------------
# M15 - ROUTES SKILLS PLUGABLES (reutilise skills.py existant)
# ---------------------------------------------------------------------------
@app.get("/api/skills")
def api_skills_get():
    """Liste + contenu des skills charges depuis le dossier skills/."""
    if not SKILLS_OK or sk is None:
        return JSONResponse({"error": "skills indisponible"})
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skills")
    return JSONResponse({"dir": d, "loaded": sk.load_skills(d)})


@app.post("/api/skills/apply")
def api_skills_apply(payload: dict):
    """Injecte un skill dans un contexte. Payload: {name, ctx}."""
    if not SKILLS_OK or sk is None:
        return JSONResponse({"error": "skills indisponible"})
    name = payload.get("name", "")
    ctx = payload.get("ctx", "")
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skills")
    return JSONResponse({"result": sk.apply_skill(name, ctx, d)})


# ---------------------------------------------------------------------------
# M21 - ROUTES CONFIDENTIALITE / SECU DEFENSIVE (reutilise security_utils.py)
# ---------------------------------------------------------------------------
@app.get("/api/security/safe")
def api_security_safe(path: str = ""):
    """Teste si 'path' reste sous D:\\Gaia (garde-fou traversal)."""
    if not SU_OK or su is None:
        return JSONResponse({"error": "security_utils indisponible"})
    base = str(gc.GAIA_BASE)
    joined = su.safe_join(base, path)
    return JSONResponse({"path": path, "safe": joined is not None,
                         "resolved": joined})


# ---------------------------------------------------------------------------
# M22 - ROUTES SANTE MATERIEL (reutilise hardware_diag.py)
# ---------------------------------------------------------------------------
@app.get("/api/health")
def api_health():
    """Diagnostic materiel (CPU/RAM/disque)."""
    if not HDIAG_OK or hd is None:
        return JSONResponse(gc.err("hardware_diag indisponible"))
    return JSONResponse(gc.ok(**hd.diagnose()))


# ---------------------------------------------------------------------------
# M14 - ROUTES HISTORIQUE CONVERSATIONNEL (persistant par identite)
# ---------------------------------------------------------------------------
@app.get("/api/chat/history")
def api_chat_history(who: str = "invite", limit: int = 50):
    """Lit les 'limit' derniers tours de conversation de 'who'."""
    if not CHAT_OK or ch is None:
        return JSONResponse({"error": "chat_history indisponible"})
    return JSONResponse({"who": who, "history": ch.history(who, limit)})


@app.post("/api/chat/append")
def api_chat_append(payload: dict):
    """Ajoute un tour. Payload: {who, role:'user'|'gaia', text}."""
    if not CHAT_OK or ch is None:
        return JSONResponse({"error": "chat_history indisponible"})
    who = payload.get("who", "invite")
    role = payload.get("role", "user")
    text = payload.get("text", "")
    if not text or not str(text).strip():
        return JSONResponse({"error": "text vide"}, status_code=400)
    entry = ch.append(str(who), str(role), str(text))
    return JSONResponse({"entry": entry})


@app.get("/api/chat/people")
def api_chat_people():
    """Liste les identites ayant un historique."""
    if not CHAT_OK or ch is None:
        return JSONResponse({"error": "chat_history indisponible"})
    return JSONResponse({"people": ch.people()})


# ---------------------------------------------------------------------------
# M19 - ROUTES RAG IMAGES (indexation photos via vision gemma4)
# ---------------------------------------------------------------------------
@app.get("/api/image-rag/info")
def api_image_rag_info():
    """Etat de l'index (nb photos, modele, dossier source)."""
    if not IMGRAG_OK or ir is None:
        return JSONResponse({"error": "image_rag indisponible"})
    return JSONResponse(ir.index_info())


@app.post("/api/image-rag/index")
def api_image_rag_index():
    """Indexe D:\\Gaia\\photos via vision gemma4 (Ollama local requis)."""
    if not IMGRAG_OK or ir is None:
        return JSONResponse({"error": "image_rag indisponible"})
    try:
        n = ir.index_photos()
        return JSONResponse({"ok": True, "photos": n})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/image-rag/query")
def api_image_rag_query(q: str = "", top_k: int = 5):
    """Requete les photos dont la description matche 'q'."""
    if not IMGRAG_OK or ir is None:
        return JSONResponse({"error": "image_rag indisponible"})
    try:
        k = max(1, min(20, int(top_k)))
    except (TypeError, ValueError):
        k = 5
    return JSONResponse({"query": q, "results": ir.query(q or "", top_k=k)})


def _pid_on_port(port):
    """Renvoie le PID qui ecoute sur 127.0.0.1:port (None si libre)."""
    import subprocess
    out = subprocess.run(["netstat", "-ano"], capture_output=True, encoding="utf-8", errors="replace", text=True).stdout
    for line in out.splitlines():
        if f":{port}" in line and "LISTENING" in line:
            parts = line.split()
            for p in reversed(parts):
                if p.isdigit():
                    return int(p)
    return None


def _free_port(port):
    """Refuse de demarrer si le port est deja pris (pas de kill auto : c'est
    l'utilisateur qui decide). Affiche le PID et la commande a lancer."""
    pid = _pid_on_port(port)
    if pid:
        print(f"[ERREUR] Le port {port} est déjà occupé par le PID {pid}.")
        print(f"         Serveur fantome detecte (sert probablement l'ancienne UI).")
        print(f"         Tuez-le manuellement :  taskkill /PID {pid} /F")
        print(f"         puis relancez supervisor.py.")
        sys.exit(1)


# ---------------------------------------------------------------------------
# MESSAGERIE (gestionnaire courriel local, chiffre, controle total)
# Flux : setup (test+store chiffre) -> list (read) -> draft (prepare) ->
#        send/cancel (validation humaine) / delete (validation humaine)
# ---------------------------------------------------------------------------
@app.post("/api/email/setup")
def api_email_setup(payload: dict):
    """Teste la connexion IMAP puis stocke (chiffre AES-GCM). Payload:
    {email, app_password}. JAMAIS en clair, JAMAIS dans le repo."""
    if not EMAIL_OK or ec is None:
        return JSONResponse({"error": "email_client indisponible"})
    email_addr = (payload.get("email") or "").strip()
    app_pw = payload.get("app_password") or ""
    if not email_addr or not app_pw:
        return JSONResponse({"error": "email + app_password requis"}, status_code=400)
    return JSONResponse(ec.save_credentials(email_addr, app_pw))


@app.get("/api/email/status")
def api_email_status():
    if not EMAIL_OK or ec is None:
        return JSONResponse({"error": "email_client indisponible"})
    return JSONResponse({"configured": ec.has_credentials()})


@app.get("/api/email/list")
def api_email_list(limit: int = 10, folder: str = "INBOX"):
    """Lecture seule (IMAP). Aucun risque."""
    if not EMAIL_OK or ec is None:
        return JSONResponse({"error": "email_client indisponible"})
    return JSONResponse(ec.list_messages(limit=limit, folder=folder))


@app.post("/api/email/draft")
def api_email_draft(payload: dict):
    """Prepare un brouillon (PAS d'envoi). Retourne draft_id + preview."""
    if not EMAIL_OK or ec is None:
        return JSONResponse({"error": "email_client indisponible"})
    to = (payload.get("to") or "").strip()
    subject = (payload.get("subject") or "").strip()
    body = payload.get("body") or ""
    if not to or not subject:
        return JSONResponse({"error": "to + subject requis"}, status_code=400)
    # validation basique email (Trust=0)
    if "@" not in to or "." not in to.split("@")[-1]:
        return JSONResponse({"error": "adresse invalide"}, status_code=400)
    return JSONResponse(ec.draft(to, subject, body))


@app.post("/api/email/send")
def api_email_send(payload: dict):
    """EXECUTE l'envoi APRES validation humaine (draft_id fourni)."""
    if not EMAIL_OK or ec is None:
        return JSONResponse({"error": "email_client indisponible"})
    draft_id = payload.get("draft_id")
    if not draft_id:
        return JSONResponse({"error": "draft_id requis"}, status_code=400)
    return JSONResponse(ec.confirm_send(draft_id))


@app.post("/api/email/cancel")
def api_email_cancel(payload: dict):
    """Annule un brouillon (aucun envoi)."""
    if not EMAIL_OK or ec is None:
        return JSONResponse({"error": "email_client indisponible"})
    return JSONResponse(ec.cancel_draft(payload.get("draft_id")))


@app.post("/api/email/delete")
def api_email_delete(payload: dict):
    """Suppression (vers Trash) APRES validation humaine. Payload: {id, folder?}."""
    if not EMAIL_OK or ec is None:
        return JSONResponse({"error": "email_client indisponible"})
    msg_id = payload.get("id")
    folder = payload.get("folder", "INBOX")
    if not msg_id:
        return JSONResponse({"error": "id requis"}, status_code=400)
    return JSONResponse(ec.delete_message(msg_id, folder=folder))


def load_gaia_cfg():
    """Config central via gaia_common (NORME: source unique de config)."""
    return gc.load_cfg()


@app.post("/api/chat")
def api_chat(payload: dict):
    """Chat ecrit via Ollama local (offline). Payload: {message, history?}.
    Modele configurable (gros modele = coherence) via D:\\Gaia\\config\\gaia.json.
    Function-calling par dispatch prompt (core.function_calling) : si le modele
    emet un bloc <<TOOL:{"name":...,"args":...}>>, l'outil est execute via le
    ToolRegistry et le resultat est renvoye dans tool_calls."""
    msg = (payload.get("message") or "").strip()
    if not msg:
        return JSONResponse({"error": "message vide"}, status_code=400)
    cfg = load_gaia_cfg()
    chat_model = cfg.get("chat_model", gc.CHAT_MODEL_DEFAULT)
    try:
        import requests as _r
        from core.function_calling import fc_system_prompt, run_function_calling
        sys_p = ("Tu es Gaia, compagnon local francophone et serviable. "
                 "Reponds de facon concise et naturelle en francais.")
        # active le function-calling (dispatch prompt)
        sys_p = sys_p + "\n\n" + fc_system_prompt()
        h = [{"role": "system", "content": sys_p}]
        hist = payload.get("history") or []
        for m in hist[-10:]:
            if isinstance(m, dict) and m.get("role") in ("user", "assistant"):
                h.append({"role": m["role"], "content": str(m["content"])[:1000]})
        h.append({"role": "user", "content": msg[:2000]})
        def _ollama_reply(model, messages):
            # OLLAMA_CHAT = endpoint OpenAI-compatible (/v1/chat/completions)
            r = _r.post(OLLAMA_CHAT, json={"model": model, "messages": messages,
                          "stream": False, "options": {"num_ctx": 2048}}, timeout=90)
            return r.json().get("choices", [{}])[0].get("message", {}).get("content", "")
        try:
            reply = _ollama_reply(chat_model, h)
        except Exception:
            # fallback modele basique
            chat_model = gc.cfg("chat_model", gc.CHAT_MODEL_DEFAULT)
            reply = _ollama_reply(chat_model, h)
        # function-calling : parse + execute les appels outils eventuels
        clean_reply, tool_calls = run_function_calling(reply)
        return JSONResponse({"reply": clean_reply.strip(), "model": chat_model,
                              "tool_calls": tool_calls})
    except Exception as e:
        return JSONResponse({"error": f"Ollama: {str(e)[:120]}"})


@app.post("/api/code_review")
def api_code_review(payload: dict):
    """Correcteur de code par Nemotron Ultra (relecture + optimisation).
    Payload: {path, model?}. Relit le fichier via modules.code_reviewer et
    renvoie {summary, issues, optimizations, fixed_code, model}.
    Modele par defaut: nemotron-3-ultra:cloud (configurable: reviewer_model)."""
    path = payload.get("path") or ""
    model = payload.get("model")
    if not path:
        return JSONResponse({"error": "path requis"}, status_code=400)
    # securise : doit etre dans le projet
    root = os.path.dirname(os.path.abspath(__file__))
    abs_path = os.path.abspath(path)
    if not abs_path.startswith(root):
        return JSONResponse({"error": "chemin hors projet interdit"}, status_code=400)
    try:
        from modules.code_reviewer import review_file
        res = review_file(abs_path, model=model)
        if not res.get("ok"):
            return JSONResponse({"error": res.get("error", "échec"), "model": res.get("model")}, status_code=500)
        return JSONResponse(res)
    except Exception as e:
        return JSONResponse({"error": f"code_review: {str(e)[:120]}"}, status_code=500)


@app.post("/api/oauth/start")
def api_oauth_start(payload: dict):
    """Demarre une connexion OAuth QR (Google/Microsoft). Retourne url+QR."""
    try:
        import oauth_qr as oq
        return JSONResponse(oq.start(payload.get("provider", "")))
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:120]})


@app.post("/api/agents/route")
def api_agents_route(payload: dict):
    """Route multi-agent (P5). Payload: {text}. Retourne {agent, action, result}."""
    try:
        import gaia_agents as ga
        return JSONResponse(ga.route((payload.get("text") or "").strip()))
    except Exception as e:
        return JSONResponse({"ok": False, "error": f"agents: {str(e)[:120]}"})


@app.post("/api/dream")
def api_dream(payload: dict):
    """Touche personnelle de l'assistant : Gaia reve a partir de ses souvenirs.
    Payload: {text?}. Retourne {text, ts, quality}."""
    try:
        import gaia_dreams as gd
        recit = (payload.get("text") or "").lower()
        if any(w in recit for w in ("dernier", "raconte", "quoi", "dis")):
            d = gd.dream_last() or gd.dream_cycle()
        else:
            d = gd.dream_cycle()
        return JSONResponse({"ok": True, "text": d.get("text"),
                             "ts": d.get("ts"), "quality": d.get("quality")})
    except Exception as e:
        return JSONResponse({"ok": False, "error": f"dream: {str(e)[:120]}"})
@app.get("/api/dream/image")
def api_dream_image():
    """Illustre le dernier reve de Gaia par une image generee (diffusion local).
    Retourne {ok, img, ...} (NORME)."""
    try:
        import gaia_dreams as gd
        import gaia_dreams_image as gdi
        d = gd.dream_last()
        if not d:
            return JSONResponse({"ok": False, "error": "aucun reve"})
        r = gdi.illustrate(d.get("text", ""), name="dream_%d" % int(time.time()))
        return JSONResponse(r)
    except Exception as e:
        return JSONResponse({"ok": False, "error": f"dream_img: {str(e)[:120]}"})


def api_oauth_poll(payload: dict):
    """Verifie l'autorisation OAuth (polling). Retourne {ok, authorized}."""
    try:
        import oauth_qr as oq
        return JSONResponse(oq.poll(payload.get("state", "")))
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:120]})


@app.post("/api/3d/generate")
def api_3d_generate(payload: dict):
    """Moteur 3D pilote par Gaia : prompt texte -> code CadQuery (nemotron) ->
    execution sandboxee (subprocess) -> STL imprimable. Trust=0: code jamais exec
    dans le serveur. Retourne {ok, stl, volume, verts, prompt} (NORME)."""
    try:
        import gaia_3d as g3
        prompt = (payload.get("prompt") or "").strip()
        if not prompt:
            return JSONResponse({"ok": False, "error": "prompt vide"})
        d = g3.generate(prompt, name=payload.get("name"), model=payload.get("model"))
        return JSONResponse(d)
    except Exception as e:
        return JSONResponse({"ok": False, "error": f"3d: {str(e)[:120]}"})


@app.get("/api/3d/list")
def api_3d_list():
    """Liste les modeles STL generes (D:\\Gaia\\models)."""
    try:
        import gaia_3d as g3
        return JSONResponse(g3.list_models())
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:120]})


@app.get("/api/oauth/status")
def api_oauth_status():
    """Etat des connexions OAuth (sans exposer les tokens)."""
    try:
        import oauth_qr as oq
        return JSONResponse({
            "google": oq.has_token("google"),
            "microsoft": oq.has_token("microsoft"),
        })
    except Exception as e:
        return JSONResponse({"error": str(e)[:120]})


# --- M14 AUTONOMIE : Boucle Agent (Observer->Reason->Act->Verify) + Auto-Eval ---
@app.post("/api/autonomy/run")
def api_autonomy_run(payload: dict):
    """Lance un cycle d'autonomie complet.
    Payload: {goal, role?, initial_observation?}
    Retourne {status, plan, history}."""
    if not AUTONOMY_OK or agent_loop is None:
        return JSONResponse({"error": "agent_loop indisponible"})
    
    goal = (payload.get("goal") or "").strip()
    if not goal:
        return JSONResponse({"error": "goal requis"}, status_code=400)
    
    role = payload.get("role", "head")  # "orchestrator" (Puissance) ou "head" (Mini-PC)
    initial_obs = payload.get("initial_observation")
    
    # Instance thread-safe
    loop = agent_loop.get_agent_loop()
    result = loop.run_cycle(goal, initial_observation=initial_obs)
    
    # Sérialiser l'historique
    history = []
    for a in result.get("history", []):
        history.append({
            "name": a.name,
            "status": a.status.value if hasattr(a.status, 'value') else str(a.status),
            "result": str(a.result)[:200] if a.result else None,
            "error": a.error,
            "duration_ms": a.duration_ms
        })
    
    return JSONResponse({
        "status": result["status"],
        "plan_reasoning": result.get("plan", {}).reasoning if result.get("plan") else None,
        "iterations": loop.state.iteration,
        "history": history
    })


@app.post("/api/autonomy/eval")
def api_autonomy_eval(payload: dict):
    """Évalue une réponse via Juge/Avocat/Évaluateur (M14).
    Payload: {question, answer, context?}
    Retourne {decision, judge_score, flaws_count, action_plan}."""
    if not AUTONOMY_OK or auto_eval is None:
        return JSONResponse({"error": "auto_eval indisponible"})
    
    question = (payload.get("question") or "").strip()
    answer = (payload.get("answer") or "").strip()
    if not question or not answer:
        return JSONResponse({"error": "question + answer requis"}, status_code=400)
    
    context = payload.get("context") or {}
    ev = auto_eval.get_auto_evaluator()
    result = ev.evaluate(question, answer, context)
    
    return JSONResponse({
        "decision": result.decision.value,
        "judge_score": result.judge.score,
        "judge_justification": result.judge.justification,
        "flaws_count": len(result.devil.flaws),
        "flaws": result.devil.flaws[:5],  # top 5
        "devil_summary": result.devil.summary,
        "action_plan": result.action_plan
    })


@app.get("/api/autonomy/status")
def api_autonomy_status():
    """Etat du moteur d'autonomie."""
    return JSONResponse({
        "autonomy_ok": AUTONOMY_OK,
        "agent_loop": "loaded" if AUTONOMY_OK and agent_loop else "missing",
        "auto_eval": "loaded" if AUTONOMY_OK and auto_eval else "missing",
    })


@app.post("/api/oauth/callback")
def api_oauth_callback(payload: dict):
    """Callback Google (PKCE). Echange le code contre un token, stocke chiffre."""
    try:
        import oauth_qr as oq
        state = payload.get("state", "")
        code = payload.get("code", "")
        r = oq.exchange_code(state, code)
        if r.get("ok"):
            return JSONResponse({"ok": True, "message": "Gaia connecté à Google"})
        return JSONResponse({"ok": False, "error": r.get('error', '')})
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:120]})


@app.get("/api/models")
def api_models(online: bool = False):
    """Liste des modeles dispo selon l'etat offline/online (source unique:
    core.models_config). online=true ajoute les modeles cloud si endpoint configure."""
    try:
        from core.models_config import list_models, is_online_endpoint_configured
        return JSONResponse({
            "ok": True,
            "online": online,
            "online_endpoint_configured": is_online_endpoint_configured(),
            "models": list_models(online),
        })
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)[:120]})


@app.get("/api/online")
def api_online():
    """Ping le endpoint online (deepseek/OpenRouter par defaut) pour confirmer l'etat online.
    Retourne {online: bool, endpoint: str}."""
    try:
        from core.models_config import deepseek_base, DEEPSEEK_MODEL
        base = deepseek_base()
        if not base or not str(base).startswith("http"):
            return JSONResponse({"online": False, "endpoint": "", "reason": "no endpoint configured"})
        # ping leger (GET sur le base, ou POST chat minimal)
        import urllib.request, json as _json
        req = urllib.request.Request(
            f"{base}/models",
            headers={"Authorization": f"Bearer {gc.cfg('deepseek_key', '')}"} if gc.cfg("deepseek_key", "") else {},
            method="GET",
        )
        try:
            urllib.request.urlopen(req, timeout=4)
            return JSONResponse({"online": True, "endpoint": base, "model": DEEPSEEK_MODEL})
        except Exception:
            # fallback: certains endpoints n'exposent pas /models -> on tente un chat ping
            try:
                _ping = urllib.request.Request(
                    f"{base}/chat/completions",
                    data=_json.dumps({
                        "model": DEEPSEEK_MODEL,
                        "messages": [{"role": "user", "content": "ping"}],
                        "max_tokens": 1,
                    }).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                urllib.request.urlopen(_ping, timeout=6)
                return JSONResponse({"online": True, "endpoint": base, "model": DEEPSEEK_MODEL})
            except Exception:
                return JSONResponse({"online": False, "endpoint": base, "reason": "unreachable"})
    except Exception as e:
        return JSONResponse({"online": False, "error": str(e)[:120]})


if __name__ == "__main__":
    import uvicorn
    import socket
    import signal
    import sys
    
    _free_port(8001)
    
    # SO_REUSEADDR pour éviter "Address already in use" après redémarrage
    def shutdown_handler(signum, frame):
        print(f"[SHUTDOWN] Signal {signum} reçu, arrêt propre...")
        sys.exit(0)
    
    signal.signal(signal.SIGTERM, shutdown_handler)
    signal.signal(signal.SIGINT, shutdown_handler)
    
    # Windows: SIGBREAK pour Ctrl+Break
    if hasattr(signal, 'SIGBREAK'):
        signal.signal(signal.SIGBREAK, shutdown_handler)
    
    uvicorn.run(
            app, 
            host="127.0.0.1", 
            port=8001, 
            log_config=None, 
            access_log=False
        )
