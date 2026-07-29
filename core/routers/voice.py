"""Router pour la voix - endpoints /api/voice* et /api/speak"""
from fastapi import APIRouter
from fastapi.responses import JSONResponse
import bootstrap
import gaia_common as gc

router = APIRouter(prefix="/api", tags=["voice"])

# Imports lazy (evite cycle bootstrap -> supervisor)
def _get_state():
    import supervisor
    return supervisor.STATE

def _get_voice_engine():
    import supervisor
    return supervisor.ve, supervisor.VOICE_OK

# ---------------------------------------------------------------------------
# POST /api/voice/start - démarre l'écoute vocale
# ---------------------------------------------------------------------------
@router.post("/voice/start")
def api_voice_start():
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        return JSONResponse({"error": "voice_engine indisponible"})
    import supervisor
    supervisor.start_voice_thread()
    return JSONResponse({"listening": True})

# ---------------------------------------------------------------------------
# POST /api/voice/stop - arrête l'écoute vocale
# ---------------------------------------------------------------------------
@router.post("/voice/stop")
def api_voice_stop():
    import supervisor
    supervisor.stop_voice_thread()
    return JSONResponse({"listening": False})

# ---------------------------------------------------------------------------
# GET /api/voice/transcript - dernier transcript + réponse
# ---------------------------------------------------------------------------
@router.get("/voice/transcript")
def api_voice_transcript():
    STATE = _get_state()
    with STATE["lock"]:
        return JSONResponse({
            "transcript": STATE["last_transcript"],
            "reply": STATE["last_reply"],
            "listening": STATE["listening"]
        })

# ---------------------------------------------------------------------------
# POST /api/voice/test - endpoint dev : tour complet micro->Ollama->TTS sans micro
# ---------------------------------------------------------------------------
@router.post("/voice/test")
def api_voice_test(payload: dict):
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        return JSONResponse({"error": "voice_engine indisponible"})
    text = payload.get("text", "")
    if not text:
        return JSONResponse({"error": "texte vide"})
    import supervisor
    reply = supervisor.voice_respond(text)
    STATE = _get_state()
    with STATE["lock"]:
        STATE["last_transcript"] = text
        STATE["last_reply"] = reply
    path = ve.speak(reply)
    return JSONResponse({"transcript": text, "reply": reply, "spoken": path is not None})

# ---------------------------------------------------------------------------
# POST /api/speak - TTS direct (texte -> audio)
# ---------------------------------------------------------------------------
@router.post("/speak")
def api_speak(payload: dict):
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        return JSONResponse({"error": "voice_engine indisponible"})
    text = payload.get("text", "")
    if not text:
        return JSONResponse({"error": "texte vide"})
    path = ve.speak(text)
    return JSONResponse({"spoken": path is not None, "path": path})

# ---------------------------------------------------------------------------
# GET /api/voice/context - contexte vocal (pour debug/monitoring)
# ---------------------------------------------------------------------------
@router.get("/voice/context")
def api_voice_context():
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        return JSONResponse({"error": "voice_engine indisponible"})
    import supervisor
    return JSONResponse({
        "model": getattr(ve, "model_name", "inconnu"),
        "sample_rate": getattr(ve, "sample_rate", 16000),
        "tts_voice": getattr(ve, "tts_voice", "inconnue")
    })

# Permet d'injecter supervisor au runtime pour les helpers
supervisor = None