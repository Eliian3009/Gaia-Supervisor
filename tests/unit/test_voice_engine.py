"""test_voice_engine.py — Tests unitaires pour le module de voix.

Couvre :
- VoiceEngine.speak()
- VoiceEngine.transcribe()
- get_engine() singleton
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# Dépendances optionnelles : les tests patchent pyttsx3 / faster_whisper.
sys.modules.setdefault("pyttsx3", MagicMock())
sys.modules.setdefault("faster_whisper", MagicMock())

from modules.voice_engine import VoiceEngine, get_engine, speak, transcribe


class TestVoiceEngineSpeak:
    """Tests de la synthèse vocale."""

    @patch("pyttsx3.init")
    def test_speak_success(self, mock_init):
        """Parole réussie."""
        mock_engine = MagicMock()
        mock_init.return_value = mock_engine

        voice = VoiceEngine()
        result = voice.speak("Bonjour")

        assert result is True
        mock_engine.say.assert_called_once_with("Bonjour")
        mock_engine.runAndWait.assert_called_once()

    @patch("pyttsx3.init")
    def test_speak_non_blocking(self, mock_init):
        """Parole non-bloquante."""
        mock_engine = MagicMock()
        mock_init.return_value = mock_engine

        voice = VoiceEngine()
        result = voice.speak("Bonjour", blocking=False)

        assert result is True
        mock_engine.say.assert_called_once()

    @patch("pyttsx3.init")
    def test_speak_error(self, mock_init):
        """Erreur de parole."""
        mock_engine = MagicMock()
        mock_engine.say.side_effect = Exception("TTS error")
        mock_init.return_value = mock_engine

        voice = VoiceEngine()
        result = voice.speak("Bonjour")

        assert result is False


class TestVoiceEngineTranscribe:
    """Tests de la reconnaissance vocale."""

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_success(self, mock_whisper):
        """Transcription réussie."""
        mock_model = MagicMock()
        mock_segments = [
            MagicMock(text="Bonjour, comment allez-vous ?"),
            MagicMock(text="Je suis Gaia-Opal."),
        ]
        mock_info = MagicMock()
        mock_info.language = "fr"
        mock_info.duration = 5.0
        mock_model.transcribe.return_value = (mock_segments, mock_info)
        mock_whisper.return_value = mock_model

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(b"RIFF" + b"\x00" * 100)
            f.flush()
            voice = VoiceEngine()
            result = voice.transcribe(f.name)

        assert result["ok"] is True
        assert "Bonjour" in result["text"]
        assert result["language"] == "fr"
        assert result["duration"] == 5.0

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_empty_audio(self, mock_whisper):
        """Transcription audio vide."""
        mock_model = MagicMock()
        mock_info = MagicMock()
        mock_info.language = "fr"
        mock_info.duration = 0.0
        mock_model.transcribe.return_value = ([], mock_info)
        mock_whisper.return_value = mock_model

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(b"RIFF" + b"\x00" * 100)
            f.flush()
            voice = VoiceEngine()
            result = voice.transcribe(f.name)

        assert result["ok"] is True
        assert result["text"] == ""

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_error(self, mock_whisper):
        """Erreur de transcription."""
        mock_whisper.side_effect = Exception("Model not found")

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(b"RIFF" + b"\x00" * 100)
            f.flush()
            voice = VoiceEngine()
            result = voice.transcribe(f.name)

        assert result["ok"] is False
        # Le module retourne "Modèle ASR non disponible" si _init_asr échoue
        assert "Modèle ASR non disponible" in result["error"] or "Model not found" in result["error"]


class TestVoiceEngineSingleton:
    """Tests du singleton."""

    @patch("pyttsx3.init")
    def test_get_engine_same_instance(self, mock_init):
        """Le singleton retourne la même instance."""
        mock_init.return_value = MagicMock()
        engine1 = get_engine()
        engine2 = get_engine()
        assert engine1 is engine2

    @patch("pyttsx3.init")
    def test_speak_function(self, mock_init):
        """La fonction speak() utilise le singleton."""
        mock_engine = MagicMock()
        mock_init.return_value = mock_engine
        result = speak("Test")
        assert result is True

    @patch("faster_whisper.WhisperModel")
    def test_transcribe_function(self, mock_whisper):
        """La fonction transcribe() utilise le singleton."""
        mock_model = MagicMock()
        mock_info = MagicMock()
        mock_info.language = "fr"
        mock_info.duration = 1.0
        mock_model.transcribe.return_value = ([MagicMock(text="test")], mock_info)
        mock_whisper.return_value = mock_model

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(b"RIFF" + b"\x00" * 100)
            f.flush()
            result = transcribe(f.name)

        assert result["ok"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])