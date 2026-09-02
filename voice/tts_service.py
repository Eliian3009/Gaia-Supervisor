# -*- coding: utf-8 -*-
"""voice/tts_service.py — service gaia.voice.tts sur le bus NATS (squelette).

Payload JSON : {"text": "...", "out_wav": "chemin optionnel"}
Réponse JSON : {"ok": true, "wav_path": "..."} ou {"ok": false, "error": "..."}.

Moteur : Piper local via voice/tts.py de gaia-stack (modèle fr_FR-siwis-medium).
Délégation en sous-processus via le venv gaia-stack (piper y est installé).

Path validation: out_wav must be under TEMP or configured voice output dir.
"""
import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from bus.client import GaiaBus  # noqa: E402
from gaia_common import GAIA_BASE, cfg

# Use config, fallback to GAIA_BASE parent/gaia-stack
GAIA_STACK_BASE = os.environ.get("GAIA_STACK_BASE",
                                 str(Path(GAIA_BASE).parent / "gaia-stack"))
TTS_REF = os.path.join(GAIA_STACK_BASE, "voice", "tts.py")
VENV_PY = os.path.join(GAIA_STACK_BASE, "venv", "Scripts", "python.exe")

# Safe output directory for generated WAV files
VOICE_OUTPUT_DIR = cfg("base_voix", os.path.join(str(GAIA_BASE), "voix"))


def synth(text: str, out_wav: str) -> str:
    """Synthèse TTS via venv gaia-stack. Valide le chemin de sortie."""
    # Validate output path: must be under VOICE_OUTPUT_DIR or TEMP
    out_path = Path(out_wav).resolve()
    safe_dirs = [Path(VOICE_OUTPUT_DIR).resolve(), Path(os.environ.get("TEMP", "."))]
    
    if not any(str(out_path).startswith(str(safe_dir)) for safe_dir in safe_dirs):
        raise ValueError(f"out_wav must be under {VOICE_OUTPUT_DIR} or TEMP, got {out_wav}")
    
    code = (
        f"import sys; sys.path.insert(0, {GAIA_STACK_BASE!r}/voice);"
        "from tts import synth; print(synth(sys.argv[1], sys.argv[2]))"
    )
    r = subprocess.run([VENV_PY, "-c", code, text, str(out_path)],
                       capture_output=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace")[-500:])
    return str(out_path)


async def handler(subject: str, payload) -> dict:
    """Async handler: run blocking TTS in thread pool."""
    try:
        loop = asyncio.get_event_loop()
        
        # Get or generate output path
        out_wav = payload.get("out_wav")
        if not out_wav:
            Path(VOICE_OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
            out_wav = os.path.join(VOICE_OUTPUT_DIR, f"gaia_tts_{int(time.time())}.wav")
        
        result = await loop.run_in_executor(None, synth, payload["text"], out_wav)
        return {"ok": True, "wav_path": result}
    except Exception as e:
        return {"ok": False, "error": f"{e.__class__.__name__}: {e}"}


def main():
    async def _run():
        bus = GaiaBus()
        await bus.connect()
        print("[tts-service] prêt — souscrit gaia.voice.tts", flush=True)
        await bus.subscribe("gaia.voice.tts", handler)
        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        finally:
            await bus.close()

    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
