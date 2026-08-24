# -*- coding: utf-8 -*-
"""voice/asr_service.py — service gaia.voice.asr sur le bus NATS (squelette).

Payload JSON : {"wav_path": "..."}
Réponse JSON : {"ok": true, "text": "..."} ou {"ok": false, "error": "..."}.

Moteur : faster-whisper local via voice/stt.py de gaia-stack (venv gaia-stack :
C:/Users/sangoku/gaia-stack/venv). Ce squelette tourne dans bus-venv sans
faster-whisper : il délègue au module si importable, sinon répond une erreur
claire. Le wiring complet vers le venv GPU est la suite prévue.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from bus.client import GaiaBus  # noqa: E402

STT_REF = r"C:\Users\sangoku\gaia-stack\voice\stt.py"
VENV_PY = r"C:\Users\sangoku\gaia-stack\venv\Scripts\python.exe"


def transcribe(wav_path: str) -> str:
    """Délègue à stt.py du venv GPU (sous-processus, isolé des deps bus)."""
    code = (
        "import sys; sys.path.insert(0, r'C:\\Users\\sangoku\\gaia-stack\\voice');"
        "from stt import transcribe; print(transcribe(sys.argv[1]))"
    )
    r = subprocess.run([VENV_PY, "-c", code, wav_path],
                       capture_output=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace")[-500:])
    return r.stdout.decode(errors="replace").strip()


def handler(subject: str, payload) -> dict:
    try:
        text = transcribe(payload["wav_path"])
        return {"ok": True, "text": text}
    except Exception as e:
        return {"ok": False, "error": f"{e.__class__.__name__}: {e}"}


def main():
    import asyncio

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
