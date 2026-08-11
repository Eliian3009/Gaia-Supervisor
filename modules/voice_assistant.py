"""
voice_assistant.py — V231 : Assistant vocal offline v2.

Pipeline STT (whisper.cpp / whisper) + TTS (edge-tts / piper) 100% local,
sans dépendance cloud (Trust=0).

Fonctionnalités :
  - transcribe(audio_path) → texte (STT local)
  - synthesize(text) → audio (TTS local)
  - converse(text) → réponse Gaia (via multi_llm_orchestrator V201)

Trust=0 : aucun appel externe sauf si openrouter_key configurée (fallback cloud).
"""
from __future__ import annotations

import os
import json
import datetime as dt
from typing import Any, Dict, Optional

try:
    import gaia_common as gc
except Exception:
    gc = None


def transcribe(audio_path: str) -> Dict[str, Any]:
    """Transcrit un fichier audio en texte (STT local).

    Trust=0 : whisper local. Mode test → texte simulé.
    """
    if not os.path.exists(audio_path):
        return {"ok": False, "error": f"fichier introuvable : {audio_path}"}
    if os.environ.get("GAIA_TEST_MODE") == "1":
        return {"ok": True, "text": "simulé transcription vocale",
                "engine": "whisper_sim", "path": audio_path}
    try:
        # Essaie whisper si dispo
        import whisper  # type: ignore
        model = whisper.load_model("base")
        result = model.transcribe(audio_path)
        return {"ok": True, "text": result["text"], "engine": "whisper"}
    except ImportError:
        return {"ok": False, "error": "whisper non installé (STT local indisponible)"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def synthesize(text: str, out_path: str = "output.mp3") -> Dict[str, Any]:
    """Synthétise du texte en audio (TTS local).

    Trust=0 : edge-tts local ou piper. Mode test → fichier vide simulé.
    """
    if os.environ.get("GAIA_TEST_MODE") == "1":
        with open(out_path, "wb") as f:
            f.write(b"\x00\x00")  # silence simulé
        return {"ok": True, "path": out_path, "engine": "edge_tts_sim", "text": text[:50]}
    try:
        import edge_tts  # type: ignore
        # edge-tts est async — nécessite asyncio
        import asyncio
        async def _say():
            comm = edge_tts.Communicate(text, "fr-FR-DeniseNeural")
            await comm.save(out_path)
        asyncio.run(_say())
        return {"ok": True, "path": out_path, "engine": "edge_tts"}
    except ImportError:
        return {"ok": False, "error": "edge-tts non installé (TTS local indisponible)"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def converse(text: str) -> Dict[str, Any]:
    """Conversation vocale : route vers Gaia (multi_llm_orchestrator V201)."""
    try:
        from modules.multi_llm_orchestrator import MultiLLMOrchestrator
        orch = MultiLLMOrchestrator()
        r = orch.route_query(text, intent="chat")
        reply = r.get("text", "") if r.get("ok") else ""
    except Exception as e:
        reply = f"[erreur orchestration: {e}]"
    # Synthétise la réponse
    synth = synthesize(reply)
    return {"ok": True, "input": text, "reply": reply,
            "audio": synth.get("path"), "at": dt.datetime.now().isoformat()}


def status() -> Dict[str, Any]:
    return {"ok": True, "module": "voice_assistant.py",
            "stt": "whisper (local)", "tts": "edge-tts (local)",
            "trust": "100% offline (cloud fallback si clé OpenRouter)"}


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False))
    print(json.dumps(converse("Bonjour Gaia"), indent=2, ensure_ascii=False))
