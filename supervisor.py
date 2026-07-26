"""
supervisor.py - Gaia-Supervisor (Milestone 1)
Serveur web LOCAL (FastAPI) : flux camera live en MJPEG (FFmpeg pipe, leger),
pilotage ON/OFF, gestionnaire de peripheriques (cameras/micros/enceintes),
et lien Ollama (@vision gemma4:12b) pour decrire l'image.
100% offline, aucune donnee externe. Theme sombre style Hermes (mix retro/moderne).

Flux video : FFmpeg capture la camera (dshow) et genere du MJPEG sur son stdout
(pipe). Un thread lit le pipe et stocke la derniere frame ; le serveur la sert
en multipart/x-mixed-replace (/video_feed). L'UI l'affiche dans un <img>
(rendu MJPEG fiable dans tous les navigateurs, contrairement a <video>).
MediaMTX est installe a cote (./mediamtx) en standby pour un routage WebRTC
multi-cam ulterieur (le flux HLS RTSP etait capricieux sous Windows).
"""
import os
import sys
import cv2
import time
import json
import base64
import subprocess
import threading
import numpy as np
import requests
from pathlib import Path
from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

import devices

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

OLLAMA_CHAT = "http://localhost:11434/v1/chat/completions"
# --- M3 : modeles LLM de reponse vocale (par ordre de preference, tous installes) ---
VOICE_LLM_MODELS = ["qwen2.5:14b-instruct-q4_K_M", "nemotron-nano:9b", "qwen2.5:3b"]
VOICE_SYSTEM = ("Tu es Gaia, un compagnon local francophone et serviable. "
                "Reponds de facon concise et naturelle en francais.")
VOICE_MAX_TOKENS = 200
VISION_MODEL = "gemma4:12b"
BASE = os.path.dirname(os.path.abspath(__file__))
FFMPEG = os.path.join(BASE, "ffmpeg", "ffmpeg-8.1.2-essentials_build", "bin", "ffmpeg.exe")

app = FastAPI(title="Gaia-Supervisor")
app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")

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
      <button class="ghost" id="btnMic" onclick="toggleVoice()">🎤 PARLER</button>
    </div>
    <div class="videowrap" id="videowrap">
      <img id="feed" alt="flux caméra">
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
  streamOn=on;
  document.getElementById('stat').textContent = on ? '[ ON ]' : '[ OFF ]';
  document.getElementById('led').className = on ? 'led on' : 'led';
  document.getElementById('ovl').textContent = on ? 'LIVE' : 'EN ATTENTE';
  document.getElementById('footstat').textContent = on ? 'flux actif' : 'prêt';
  if(on){
    // recharge propre : vide src, attend 1 tick, puis remet (evite le 0 fps au 1er lancement)
    feed.removeAttribute('src');
    requestAnimationFrame(()=>{ startStream(); });
  } else {
    feed.removeAttribute('src');
  }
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
async function pollFaces(){
  try{
    const r=await (await fetch('/api/faces')).json();
    const names=r.faces.map(f=>f.name+' ('+f.score+')').join(', ')||'--';
    document.getElementById('reco').textContent='RECO: '+names+(r.motion?' · 🏃':'');
  }catch(e){}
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


def mjpeg_reader(proc):
    """Thread : lit le flux MJPEG sur stdout de FFmpeg et stocke la derniere frame."""
    buf = b""
    while True:
        chunk = proc.stdout.read(4096)
        if not chunk:
            break
        buf += chunk
        # decoupe sur le delimiteur JPEG (SOI .. EOI)
        start = buf.find(b"\xff\xd8")
        end = buf.find(b"\xff\xd9")
        while start != -1 and end != -1 and end > start:
            jpg = buf[start:end + 2]
            with STATE["lock"]:
                STATE["latest_jpg"] = jpg
            buf = buf[end + 2:]
            start = buf.find(b"\xff\xd8")
            end = buf.find(b"\xff\xd9")
    # fin du flux
    with STATE["lock"]:
        STATE["latest_jpg"] = None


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
    """Renvoie la frame courante pour le provider de detect_faces_robust."""
    with STATE["lock"]:
        jpg = STATE["latest_jpg"]
    if jpg is None:
        return None
    import cv2
    return cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)


def start_recognition_thread():
    """Demarre le thread de reconnaissance si pas deja actif."""
    if STATE["recog_thread"] is None or not STATE["recog_thread"].is_alive():
        t = threading.Thread(target=recognition_loop, daemon=True)
        t.start()
        STATE["recog_thread"] = t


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
@app.get("/", response_class=HTMLResponse)
def index():
    return HTML


@app.get("/api/devices")
def api_devices():
    return JSONResponse(devices.list_all())


def gen_mjpeg():
    """Generateur MJPEG : sert la derniere frame en multipart/x-mixed-replace."""
    boundary = b"frame"
    while True:
        with STATE["lock"]:
            jpg = STATE["latest_jpg"]
            running = STATE["running"]
        if not running or jpg is None:
            time.sleep(0.1)
            continue
        yield (b"--" + boundary + b"\r\n"
               b"Content-Type: image/jpeg\r\n"
               b"Content-Length: " + str(len(jpg)).encode() + b"\r\n\r\n" + jpg + b"\r\n")
        time.sleep(0.05)


@app.get("/video_feed")
def video_feed():
    return StreamingResponse(gen_mjpeg(), media_type="multipart/x-mixed-replace; boundary=frame")


@app.post("/api/run")
def api_run(payload: dict):
    running = bool(payload.get("running", False))
    cam_index = int(payload.get("cam_index", 0))
    quality = int(payload.get("quality", 60))
    with STATE["lock"]:
        # stop existant (FFmpeg + thread lecteur)
        if STATE["ffmpeg"] is not None:
            try:
                STATE["ffmpeg"].terminate()
            except Exception:
                pass
            STATE["ffmpeg"] = None
        STATE["latest_jpg"] = None
        STATE["running"] = False
        STATE["quality"] = quality
    if running:
        cams = devices.list_cameras()
        if not any(c["index"] == cam_index for c in cams):
            return JSONResponse({"running": False, "error": f"camera #{cam_index} introuvable"})
        cam_name = camera_friendly_name(cams, cam_index)
        fproc = start_ffmpeg_mjpeg(cam_name, quality)
        t = threading.Thread(target=mjpeg_reader, args=(fproc,), daemon=True)
        t.start()
        with STATE["lock"]:
            STATE["cam_index"] = cam_index
            STATE["ffmpeg"] = fproc
            STATE["running"] = True
            start_recognition_thread()  # Phase 1: thread de reco arriere-plan
        # attendre que la 1ere frame arrive (pas de sleep aveugle)
        t0 = time.time()
        ok = False
        while time.time() - t0 < 8:
            with STATE["lock"]:
                if STATE["latest_jpg"] is not None:
                    ok = True
                    break
            time.sleep(0.1)
        if not ok:
            try:
                fproc.terminate()
            except Exception:
                pass
            with STATE["lock"]:
                STATE["ffmpeg"] = None
                STATE["running"] = False
            return JSONResponse({"running": False, "error": "FFmpeg n'a pas produit de frame (camera accessible ?)"})
    return JSONResponse({"running": STATE["running"], "cam_index": cam_index})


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


@app.get("/api/faces")
def api_faces():
    """Renvoie les visages detectes/reconnus (Phase 1)."""
    with STATE["lock"]:
        faces = STATE["last_faces"]
        motion = STATE["motion"]
        ok = FACE_ENGINE_OK
    return JSONResponse({"faces": faces, "motion": motion, "face_engine_ok": ok})


@app.post("/api/recognize")
def api_recognize():
    """Force une reconnaissance immediate (Phase 1)."""
    if not FACE_ENGINE_OK or fe is None:
        return JSONResponse({"error": "face_engine indisponible"})
    with STATE["lock"]:
        jpg = STATE["latest_jpg"]
        running = STATE["running"]
    if not running or jpg is None:
        return JSONResponse({"error": "camera inactive"})
    try:
        eng = fe.get_engine()
        faces = eng.detect_faces_robust(lambda: _frame_for_reco(), n=5, min_presence=2)
        result = []
        for f in faces:
            name, score = eng.identify(f["embedding"])
            result.append({"name": name, "bbox": f["bbox"], "score": round(score, 2)})
            if name.startswith("inconnu"):
                eng.save_unknown(cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR), name)
        with STATE["lock"]:
            STATE["last_faces"] = result
        return JSONResponse({"faces": result})
    except Exception as e:
        return JSONResponse({"error": str(e)})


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
    """Ajoute une entree agenda. Payload: {texte, heure?} (heure 'HH:MM').
    Validation stricte (R5) : texte str bornee, heure regex, pas d'eval/exec."""
    if not DAILY_OK or da is None:
        return JSONResponse({"error": "daily_agent indisponible"})
    texte = payload.get("texte", "")
    heure = payload.get("heure")
    item = da.agenda_add(texte, heure)
    if item is None:
        return JSONResponse({"error": "texte vide ou invalide (heure HH:MM)"}, status_code=400)
    return JSONResponse({"item": item})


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


def _pid_on_port(port):
    """Renvoie le PID qui ecoute sur 127.0.0.1:port (None si libre)."""
    import subprocess
    out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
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
        print(f"[ERREUR] Le port {port} est deja occupe par le PID {pid}.")
        print(f"         Serveur fantome detecte (sert probablement l'ancienne UI).")
        print(f"         Tuez-le manuellement :  taskkill /PID {pid} /F")
        print(f"         puis relancez supervisor.py.")
        sys.exit(1)


if __name__ == "__main__":
    import uvicorn
    _free_port(8001)
    uvicorn.run(app, host="127.0.0.1", port=8001)
