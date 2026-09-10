"""modules/voice_engine.py — Synthèse vocale (TTS) et reconnaissance vocale (STT).

TTS: edge-tts (gratuit, voix Microsoft) ou pyttsx3 (offline)
STT: whisper.cpp (offline) ou reconnaissance vocale Windows
"""
from __future__ import annotations

import asyncio
import logging
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Dossier de cache pour les fichiers audio
CACHE_DIR = Path("C:/Users/sangoku/Gaia-Supervisor/output/audio")
CACHE_DIR.mkdir(parents=True, exist_ok=True)


class VoiceEngine:
    """Moteur vocal — TTS + STT."""
    
    def __init__(self):
        self.tts_engine = None
        self.stt_engine = None
        self._is_speaking = False
        self._is_listening = False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TTS — Synthèse vocale
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def speak_edge_tts(self, text: str, voice: str = "fr-FR-HenriNeural") -> Optional[str]:
        """TTS avec edge-tts (gratuit, voix Microsoft)."""
        try:
            import edge_tts
        except ImportError:
            logger.error("edge-tts non installé. pip install edge-tts")
            return None
        
        self._is_speaking = True
        filename = CACHE_DIR / f"tts_{int(time.time())}.mp3"
        
        try:
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(filename))
            
            # Lecture du fichier audio
            self._play_audio(str(filename))
            return str(filename)
        except Exception as e:
            logger.error(f"Erreur TTS: {e}")
            return None
        finally:
            self._is_speaking = False
    
    def speak_pyttsx3(self, text: str, rate: int = 150) -> bool:
        """TTS offline avec pyttsx3."""
        try:
            import pyttsx3
        except ImportError:
            logger.error("pyttsx3 non installé. pip install pyttsx3")
            return False
        
        if self.tts_engine is None:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', rate)
        
        self._is_speaking = True
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            return True
        except Exception as e:
            logger.error(f"Erreur TTS: {e}")
            return False
        finally:
            self._is_speaking = False
    
    def speak(self, text: str, method: str = "edge") -> Optional[str]:
        """Synthèse vocale (méthode: edge ou pyttsx3)."""
        if method == "edge":
            return asyncio.run(self.speak_edge_tts(text))
        else:
            self.speak_pyttsx3(text)
            return None
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STT — Reconnaissance vocale
    # ═══════════════════════════════════════════════════════════════════════════
    
    def listen_whisper(self, duration: int = 5, model: str = "base") -> Optional[str]:
        """STT avec whisper.cpp (offline)."""
        try:
            import whisper
        except ImportError:
            logger.error("whisper non installé. pip install openai-whisper")
            return None
        
        if self.stt_engine is None:
            self.stt_engine = whisper.load_model(model)
        
        self._is_listening = True
        filename = CACHE_DIR / f"stt_{int(time.time())}.wav"
        
        try:
            # Enregistrement audio
            self._record_audio(str(filename), duration)
            
            # Transcription
            result = self.stt_engine.transcribe(str(filename))
            text = result.get("text", "").strip()
            return text if text else None
        except Exception as e:
            logger.error(f"Erreur STT: {e}")
            return None
        finally:
            self._is_listening = False
    
    def listen_windows(self, duration: int = 5) -> Optional[str]:
        """STT avec reconnaissance vocale Windows (SAPI)."""
        try:
            import win32com.client
            import pythoncom
        except ImportError:
            logger.error("pywin32 non installé. pip install pywin32")
            return None
        
        self._is_listening = True
        
        try:
            pythoncom.CoInitialize()
            
            # Créer le recognizer
            recognizer = win32com.client.Dispatch("SAPI.SpInProcRecognizer")
            recognizer.AudioInputStream = win32com.client.Dispatch("SAPI.SpMMAudioIn")
            
            # Contexte de reconnaissance
            context = recognizer.CreateRecoContext()
            grammar = context.CreateGrammar()
            grammar.DictationSetState(1)  # Activer la dictée
            
            # Enregistrement et reconnaissance
            time.sleep(duration)
            
            # Récupérer le résultat
            # Note: ceci est simplifié, une vraie implémentation nécessite
            # un événement de callback pour capturer le texte
            return None
        except Exception as e:
            logger.error(f"Erreur STT Windows: {e}")
            return None
        finally:
            self._is_listening = False
            pythoncom.CoUninitialize()
    
    def listen(self, duration: int = 5, method: str = "whisper") -> Optional[str]:
        """Reconnaissance vocale (méthode: whisper ou windows)."""
        if method == "whisper":
            return self.listen_whisper(duration)
        else:
            return self.listen_windows(duration)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Utilitaires
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _play_audio(self, filepath: str):
        """Lit un fichier audio."""
        try:
            import winsound
            winsound.PlaySound(filepath, winsound.SND_FILENAME)
        except:
            # Fallback avec subprocess
            subprocess.Popen(
                ["start", "", filepath],
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
    
    def _record_audio(self, filepath: str, duration: int):
        """Enregistre l'audio du microphone."""
        # Utiliser sox ou un outil similaire
        # Pour l'instant, on utilise une approche simplifiée
        subprocess.run(
            ["ffmpeg", "-f", "dshow", "-i", "audio=Microphone", 
             "-t", str(duration), "-y", filepath],
            capture_output=True,
            timeout=duration + 5,
        )
    
    @property
    def is_speaking(self) -> bool:
        return self._is_speaking
    
    @property
    def is_listening(self) -> bool:
        return self._is_listening
    
    def get_available_voices(self) -> list[dict]:
        """Liste les voix TTS disponibles."""
        voices = []
        try:
            import edge_tts
            # Voix edge-tts populaires pour le français
            voices = [
                {"id": "fr-FR-HenriNeural", "name": "Henri", "gender": "M"},
                {"id": "fr-FR-DeniseNeural", "name": "Denise", "gender": "F"},
                {"id": "fr-FR-AlainNeural", "name": "Alain", "gender": "M"},
                {"id": "fr-FR-BrigitteNeural", "name": "Brigitte", "gender": "F"},
                {"id": "fr-CA-AntoineNeural", "name": "Antoine", "gender": "M"},
                {"id": "fr-CA-JeanNeural", "name": "Jean", "gender": "M"},
            ]
        except ImportError:
            pass
        return voices


# Instance globale
voice_engine = VoiceEngine()
