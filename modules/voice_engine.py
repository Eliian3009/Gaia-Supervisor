"""
voice_engine.py - Moteur de VOIX LOCAL (STT + TTS) pour Gaia-Supervisor.
Milestone 3 - 100% offline, aucun appel cloud.

  - STT : faster-whisper (CTranslate2, GPU RTX 4070 Ti si dispo, sinon CPU)
  - TTS : Piper (modele local francais, offline)
  - Personnalisation : choix du timbre + vitesse + volume, sauvegardes dans
    gc.cfg("base", r"D:\Gaia").json (la voix s'ajuste selon tes demandes)
  - Registry d'adaptation : si tu dis "parle plus lent", on note la pref.

Tout est local. Aucune donnee ne sort de la machine.
"""
import os
import json
import subprocess
import threading
import gaia_common as gc  # NORME: chemins via cfg (base_voix)

BASE_VOIX = gc.cfg("base_voix", r"D:\Gaia\voix")
PREFS = os.path.join(BASE_VOIX, "prefs.json")
PIPER_DIR = os.path.join(BASE_VOIX, "piper")
PIPER_EXE = os.path.join(PIPER_DIR, "piper.exe")
PIPER_MODEL = os.path.join(PIPER_DIR, "fr_FR-siwis-medium.onnx")
PIPER_CFG = os.path.join(PIPER_DIR, "fr_FR-siwis-medium.onnx.json")

DEFAULT_PREFS = {
    "tts_voice": "fr_FR-siwis-medium",
    "tts_speed": 1.0,
    "tts_volume": 1.0,
    "stt_model": "small",
    "wake_word": "gaia",
    "auto_adjust": True,
}

_lock = threading.Lock()
_stt = None
PREFS_DATA = None


def _load_prefs():
    os.makedirs(BASE_VOIX, exist_ok=True)
    if os.path.exists(PREFS):
        try:
            with open(PREFS, "r", encoding="utf-8") as f:
                p = json.load(f)
            return {**DEFAULT_PREFS, **p}
        except Exception:
            pass
    return dict(DEFAULT_PREFS)


def _save_prefs(p):
    os.makedirs(BASE_VOIX, exist_ok=True)
    with open(PREFS, "w", encoding="utf-8") as f:
        json.dump(p, f, indent=2)


PREFS_DATA = _load_prefs()


def get_prefs():
    return dict(PREFS_DATA)


def set_pref(key, value):
    global PREFS_DATA
    with _lock:
        PREFS_DATA[key] = value
        _save_prefs(PREFS_DATA)
    return dict(PREFS_DATA)


def apply_feedback(text):
    """Ajuste la voix selon un retour utilisateur. Retourne un message ou None."""
    t = (text or "").lower()
    changed = False
    if "plus lent" in t or "lentement" in t:
        PREFS_DATA["tts_speed"] = max(0.5, PREFS_DATA["tts_speed"] - 0.15)
        changed = True
    elif "plus rapide" in t or "vite" in t:
        PREFS_DATA["tts_speed"] = min(2.0, PREFS_DATA["tts_speed"] + 0.15)
        changed = True
    if "plus fort" in t or " fort" in t:
        PREFS_DATA["tts_volume"] = min(2.0, PREFS_DATA["tts_volume"] + 0.2)
        changed = True
    elif "plus doux" in t or "doucement" in t or " bas" in t:
        PREFS_DATA["tts_volume"] = max(0.3, PREFS_DATA["tts_volume"] - 0.2)
        changed = True
    if changed and PREFS_DATA.get("auto_adjust", True):
        _save_prefs(PREFS_DATA)
        return f"Compris, j'ajuste ma voix (vitesse {PREFS_DATA['tts_speed']:.2f}, volume {PREFS_DATA['tts_volume']:.2f})."
    return None


# ---------------------------------------------------------------------------
# STT (faster-whisper)
# ---------------------------------------------------------------------------
def get_stt():
    global _stt
    if _stt is None:
        from faster_whisper import WhisperModel
        import torch
        model = PREFS_DATA.get("stt_model", "small")
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        _stt = WhisperModel(model, device=dev, compute_type="int8")
    return _stt


def transcribe(audio_path, language="fr"):
    model = get_stt()
    segments, _ = model.transcribe(audio_path, language=language, beam_size=5)
    return " ".join(s.text for s in segments).strip()


# ---------------------------------------------------------------------------
# TTS (Piper)
# ---------------------------------------------------------------------------
def speak(text):
    """Lit le texte a voix haute via Piper (offline, module Python).

    Retourne le chemin du wav genere, ou None si echec / modele absent.
    """
    if not os.path.exists(PIPER_MODEL):
        return None
    try:
        import sounddevice as sd
        import soundfile as sf
        import numpy as np
        from piper import PiperVoice, SynthesisConfig
        voice = PiperVoice.load(PIPER_MODEL, PIPER_CFG, use_cuda=False)
        speed = max(0.5, min(2.0, PREFS_DATA.get("tts_speed", 1.0)))
        wav = os.path.join(BASE_VOIX, "out.wav")
        chunks = []
        for chunk in voice.synthesize(text, SynthesisConfig(length_scale=1.0 / speed)):
            chunks.append(chunk.audio_float_array)
        audio = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.float32)
        sr = chunk.sample_rate if chunks else 22050
        sf.write(wav, audio, sr)
        data, sr2 = sf.read(wav)
        vol = PREFS_DATA.get("tts_volume", 1.0)
        sd.play(data * vol, sr2)
        sd.wait()
        return wav
    except Exception:
        return None


if __name__ == "__main__":
    import torch
    gc.log_event("auto", "[voice_engine] prefs:", json.dumps(get_prefs(), indent=2), "info")
    gc.log_event("auto", "[voice_engine] STT device:", "cuda" if torch.cuda.is_available() else "cpu")
