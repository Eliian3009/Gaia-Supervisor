# -*- coding: utf-8 -*-
"""voice/asr_service.py — service gaia.voice.asr sur le bus NATS (squelette).

Payload JSON : {"wav_path": "..."}
Réponse JSON : {"ok": true, "text": "..."} ou {"ok": false, "error": "..."}.

Moteur : faster-whisper local via voice/stt.py de gaia-stack (venv gaia-stack).
Ce squelette tourne dans bus-venv sans faster-whisper : il délègue au module si
importable, sinon répond une erreur claire. Le wiring complet vers le venv GPU
est la suite prévue.

Handlers run in thread pool to avoid blocking NATS asyncio loop.
"""
import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from bus.client import GaiaBus  # noqa: E402
from gaia_common import GAIA_BASE

# Use config, fallback to GAIA_BASE parent/gaia-stack
GAIA_STACK_BASE = os.environ.get("GAIA_STACK_BASE",
                                 str(Path(GAIA_BASE).parent / "gaia-stack"))
STT_REF = os.path.join(GAIA_STACK_BASE, "voice", "stt.py")
VENV_PY = os.path.join(GAIA_STACK_BASE, "venv", "Scripts", "python.exe")


def transcribe(wav_path: str) -> str:
    """Délègue à stt.py du venv GPU (sous-processus, isolé des deps bus)."""
    code = (
        f"import sys; sys.path.insert(0, {GAIA_STACK_BASE!r}/voice);"
        "from stt import transcribe; print(transcribe(sys.argv[1]))"
    )
    r = subprocess.run([VENV_PY, "-c", code, wav_path],
                       capture_output=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace")[-500:])
    return r.stdout.decode(errors="replace").strip()


async def handler(subject: str, payload) -> dict:
    """Async handler: run blocking transcribe in thread pool."""
    try:
        loop = asyncio.get_event_loop()
        text = await loop.run_in_executor(None, transcribe, payload["wav_path"])
        return {"ok": True, "text": text}
    except Exception as e:
        return {"ok": False, "error": f"{e.__class__.__name__}: {e}"}


def main():
    async def _run():
        bus = GaiaBus()
        await bus.connect()
        print("[asr-service] prêt — souscrit gaia.voice.asr", flush=True)
        await bus.subscribe("gaia.voice.asr", handler)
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
