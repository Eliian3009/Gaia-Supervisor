"""voice_engine.py — Module de voix locale pour Gaia-Opal V2.

Capacités :
- ASR (Automatic Speech Recognition) : faster-whisper (local)
- TTS (Text-to-Speech) : pyttsx3 (local, Windows SAPI5)

TRUST=0 : tout est local, aucun appel cloud.
"""
from __future__ import annotations

import logging
import tempfile
import threading
from pathlib import Path
from typing import Optional

logger = logging.getLogger("voice_engine")

# Configuration
DEFAULT_ASR_MODEL = "base"  # tiny, base, small, medium, large-v3
DEFAULT_TTS_RATE = 150
DEFAULT_TTS_VOLUME = 0.9


class VoiceEngine:
    """Engine de voix locale (ASR + TTS)."""
    
    def __init__(
        self,
        asr_model: str = DEFAULT_ASR_MODEL,
        tts_rate: int = DEFAULT_TTS_RATE,
        tts_volume: float = DEFAULT_TTS_VOLUME,
    ):
        self.asr_model_name = asr_model
        self.tts_rate = tts_rate
        self.tts_volume = tts_volume
        self._asr_model = None
        self._tts_engine = None
        self._init_tts()
    
    def _init_tts(self):
        """Initialiser le moteur TTS."""
        try:
            import pyttsx3
            self._tts_engine = pyttsx3.init()
            self._tts_engine.setProperty("rate", self.tts_rate)
            self._tts_engine.setProperty("volume", self.tts_volume)
        except Exception as e:
            logger.error("Erreur init TTS: %s", e)
    
    def _init_asr(self):
        """Initialiser le modèle ASR (lazy loading)."""
        if self._asr_model is not None:
            return
        try:
            from faster_whisper import WhisperModel
            self._asr_model = WhisperModel(
                self.asr_model_name,
                device="cpu",
                compute_type="int8",
            )
        except Exception as e:
            logger.error("Erreur init ASR: %s", e)
    
    def speak(self, text: str, blocking: bool = True) -> bool:
        """Lire un texte à voix haute.
        
        Args:
            text: Texte à lire
            blocking: Attendre la fin de la lecture
        
        Returns:
            True si succès
        """
        if not self._tts_engine:
            logger.error("Moteur TTS non initialisé")
            return False
        
        try:
            self._tts_engine.say(text)
            if blocking:
                self._tts_engine.runAndWait()
            else:
                threading.Thread(
                    target=self._tts_engine.runAndWait,
                    daemon=True,
                ).start()
            return True
        except Exception as e:
            logger.error("Erreur speak: %s", e)
            return False
    
    def transcribe(self, audio_path: str | Path) -> dict:
        """Transcrire un fichier audio en texte.
        
        Args:
            audio_path: Chemin vers le fichier audio
        
        Returns:
            {"ok": bool, "text": str, "error": str}
        """
        try:
            self._init_asr()
            if not self._asr_model:
                return {"ok": False, "error": "Modèle ASR non disponible"}
            
            segments, info = self._asr_model.transcribe(
                str(audio_path),
                language="fr",
                beam_size=5,
            )
            
            text = " ".join(seg.text for seg in segments)
            return {
                "ok": True,
                "text": text.strip(),
                "language": info.language,
                "duration": info.duration,
            }
        except Exception as e:
            logger.error("Erreur transcribe: %s", e)
            return {"ok": False, "error": str(e)}
    
    def speak_text(self, text: str) -> bool:
        """Alias pour speak()."""
        return self.speak(text, blocking=True)
    
    def stop(self):
        """Arrêter la lecture en cours."""
        if self._tts_engine:
            try:
                self._tts_engine.stop()
            except Exception:
                pass


# ─── Fonctions simples (API bas niveau) ──────────────────────────────────────

_engine: Optional[VoiceEngine] = None


def get_engine() -> VoiceEngine:
    """Retourner l'engine voix (singleton)."""
    global _engine
    if _engine is None:
        _engine = VoiceEngine()
    return _engine


def speak(text: str, blocking: bool = True) -> bool:
    """Lire un texte à voix haute."""
    return get_engine().speak(text, blocking)


def transcribe(audio_path: str | Path) -> dict:
    """Transcrire un fichier audio."""
    return get_engine().transcribe(audio_path)


def stop():
    """Arrêter la lecture."""
    get_engine().stop()


# ─── CLI ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python voice_engine.py speak <texte>")
        print("  python voice_engine.py transcribe <audio.wav>")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "speak":
        text = " ".join(sys.argv[2:])
        print(f"Parole: {text}")
        speak(text)
    
    elif cmd == "transcribe":
        audio = sys.argv[2]
        print(f"Transcription de {audio}...")
        result = transcribe(audio)
        if result["ok"]:
            print(f"\nTexte: {result['text']}")
            print(f"Langue: {result['language']}")
            print(f"Durée: {result['duration']:.1f}s")
        else:
            print(f"Erreur: {result['error']}")
    
    else:
        print(f"Commande inconnue: {cmd}")
