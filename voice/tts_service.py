# -*- coding: utf-8 -*-
"""voice/tts_service.py — service gaia.voice.tts sur le bus NATS (squelette).

Payload JSON : {"text": "...", "out_wav": "chemin optionnel"}
Réponse JSON : {"ok": true, "wav_path": "..."} ou {"ok": false, "error": "..."}.

Moteur : Piper local via voice/tts.py (modèle fr_FR-siwis-medium).
Délégation en sous-processus via l'interpréteur configuré (gc.cfg('python_exe')).
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from bus.client import GaiaBus  # noqa: E402
from core import gaia_common as gc  # noqa: E402

TTS_REF = os.path.join(HERE, "tts.py")
VENV_PY = str(gc.cfg("python_exe") or sys.executable)
_VOICE_DIR = str(gc.cfg("voice_dir") or HERE)


def synth(text: str, out_wav: str) -> str:
    code = (
        f"import sys; sys.path.insert(0, {_VOICE_DIR!r});"
        "from tts import synth; print(synth(sys.argv[1], sys.argv[2]))"
    )
    r = subprocess.run([VENV_PY, "-c", code, text, out_wav],
                       capture_output=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode(errors="replace")[-500:])
    return out_wav


def handler(subject: str, payload) -> dict:
    try:
        out = payload.get("out_wav") or os.path.join(
            os.environ.get("TEMP", "."), f"gaia_tts_{int(time.time())}.wav")
        synth(payload["text"], out)
        return {"ok": True, "wav_path": out}
    except Exception as e:
        return {"ok": False, "error": f"{e.__class__.__name__}: {e}"}


def main():
    import asyncio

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
