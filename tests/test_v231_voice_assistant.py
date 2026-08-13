"""
tests/test_v231_voice_assistant.py — V231 : Assistant vocal offline v2.

Valide modules/voice_assistant.py (GAIA_TEST_MODE=1 → simulation) :
  1. status() liste stt/tts + trust offline.
  2. transcribe() fichier inexistant → refusé.
  3. transcribe() simulé → ok + text + engine whisper_sim.
  4. synthesize() simulé → ok + path créé.
  5. converse() → input + reply + audio + at.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["GAIA_TEST_MODE"] = "1"
os.environ["PYTHONPATH"] = ""

ROOT = Path(r"C:/Users/sangoku/Documents/Gaia-Opal-Work")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, f"{ROOT}/core")


def test_status():
    from modules import voice_assistant as va
    s = va.status()
    assert s["ok"] is True
    assert s["module"] == "voice_assistant.py"
    assert "whisper" in s["stt"]
    assert "offline" in s["trust"]


def test_transcribe_missing():
    from modules import voice_assistant as va
    r = va.transcribe("fichier_inexistant.wav")
    assert r["ok"] is False


def test_transcribe_sim():
    from modules import voice_assistant as va
    # Crée un faux fichier audio
    p = Path("fake_audio.wav")
    p.write_bytes(b"\x00" * 100)
    r = va.transcribe("fake_audio.wav")
    p.unlink()
    assert r["ok"] is True
    assert r["engine"] == "whisper_sim"
    assert len(r["text"]) > 0


def test_synthesize():
    from modules import voice_assistant as va
    r = va.synthesize("Bonjour", "out.mp3")
    assert r["ok"] is True
    assert Path(r["path"]).exists()
    Path(r["path"]).unlink()


def test_converse():
    from modules import voice_assistant as va
    r = va.converse("Salut Gaia")
    assert r["ok"] is True
    assert "input" in r and "reply" in r and "audio" in r
    if r["audio"] and Path(r["audio"]).exists():
        Path(r["audio"]).unlink()


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
