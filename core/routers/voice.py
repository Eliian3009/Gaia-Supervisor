"""Router pour la voix - endpoints /api/voice* et /api/speak"""
from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api", tags=["voice"])

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Modèles Pydantic pour validation et documentation OpenAPI
# ---------------------------------------------------------------------------
class VoiceTestRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Texte à traiter (STT simulé -> LLM -> TTS)")

class SpeakRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Texte à synthétiser en audio")

class VoiceTranscriptResponse(BaseModel):
    transcript: str | None
    reply: str | None
    listening: bool

class VoiceContextResponse(BaseModel):
    model: str
    sample_rate: int
    tts_voice: str

class GenericResponse(BaseModel):
    listening: bool | None = None
    spoken: bool | None = None
    path: str | None = None
    transcript: str | None = None
    reply: str | None = None
    error: str | None = None

# ---------------------------------------------------------------------------
# Accès au supervisor via module-level lazy init (évite cycles d'import)
# ---------------------------------------------------------------------------
_supervisor_module: Any = None
_voice_engine: Any = None
_voice_ok: bool = False

def _ensure_supervisor() -> None:
    """Charge le module supervisor une seule fois."""
    global _supervisor_module, _voice_engine, _voice_ok
    if _supervisor_module is None:
        import supervisor as _sup
        _supervisor_module = _sup
        _voice_engine = getattr(_sup, "ve", None)
        _voice_ok = getattr(_sup, "VOICE_OK", False)
        log.debug("Supervisor module loaded for voice router")

def _get_state() -> dict:
    _ensure_supervisor()
    return _supervisor_module.STATE

def _get_voice_engine() -> tuple[Any, bool]:
    _ensure_supervisor()
    return _voice_engine, _voice_ok

# ---------------------------------------------------------------------------
# POST /api/voice/start - démarre l'écoute vocale
# ---------------------------------------------------------------------------
@router.post("/voice/start", response_model=GenericResponse)
def api_voice_start() -> GenericResponse:
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="voice_engine indisponible")
    _ensure_supervisor()
    _supervisor_module.start_voice_thread()
    log.info("Voice listening started via API")
    return GenericResponse(listening=True)

# ---------------------------------------------------------------------------
# POST /api/voice/stop - arrête l'écoute vocale
# ---------------------------------------------------------------------------
@router.post("/voice/stop", response_model=GenericResponse)
def api_voice_stop() -> GenericResponse:
    _ensure_supervisor()
    _supervisor_module.stop_voice_thread()
    log.info("Voice listening stopped via API")
    return GenericResponse(listening=False)

# ---------------------------------------------------------------------------
# GET /api/voice/transcript - dernier transcript + réponse
# ---------------------------------------------------------------------------
@router.get("/voice/transcript", response_model=VoiceTranscriptResponse)
def api_voice_transcript() -> VoiceTranscriptResponse:
    STATE = _get_state()
    with STATE["lock"]:
        return VoiceTranscriptResponse(
            transcript=STATE.get("last_transcript"),
            reply=STATE.get("last_reply"),
            listening=STATE.get("listening", False)
        )

# ---------------------------------------------------------------------------
# POST /api/voice/test - endpoint dev : tour complet micro->Ollama->TTS sans micro
# ---------------------------------------------------------------------------
@router.post("/voice/test", response_model=GenericResponse)
def api_voice_test(payload: VoiceTestRequest) -> GenericResponse:
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="voice_engine indisponible")

    _ensure_supervisor()
    text = payload.text
    reply = _supervisor_module.voice_respond(text)

    STATE = _get_state()
    with STATE["lock"]:
        STATE["last_transcript"] = text
        STATE["last_reply"] = reply

    path = ve.speak(reply)
    log.debug("Voice test completed: transcript=%r reply=%r spoken=%s", text, reply, path is not None)
    return GenericResponse(transcript=text, reply=reply, spoken=path is not None)

# ---------------------------------------------------------------------------
# POST /api/speak - TTS direct (texte -> audio)
# ---------------------------------------------------------------------------
@router.post("/speak", response_model=GenericResponse)
def api_speak(payload: SpeakRequest) -> GenericResponse:
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="voice_engine indisponible")

    path = ve.speak(payload.text)
    log.debug("TTS speak: text=%r path=%s", payload.text, path)
    return GenericResponse(spoken=path is not None, path=path)

# ---------------------------------------------------------------------------
# GET /api/voice/context - contexte vocal (pour debug/monitoring)
# ---------------------------------------------------------------------------
@router.get("/voice/context", response_model=VoiceContextResponse)
def api_voice_context() -> VoiceContextResponse:
    ve, ok = _get_voice_engine()
    if not ok or ve is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="voice_engine indisponible")

    return VoiceContextResponse(
        model=getattr(ve, "model_name", "inconnu"),
        sample_rate=getattr(ve, "sample_rate", 16000),
        tts_voice=getattr(ve, "tts_voice", "inconnue")
    )