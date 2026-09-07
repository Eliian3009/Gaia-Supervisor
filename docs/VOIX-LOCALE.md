# Voix Locale — Whisper + pyttsx3

**Date :** 2026-09-06  
**Module :** `modules/voice_engine.py`

---

## Composants

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| ASR | faster-whisper | Reconnaissance vocale |
| TTS | pyttsx3 (SAPI5) | Synthèse vocale |
| Audio | sounddevice | Capture/lecture |

---

## Utilisation

```python
from modules.voice_engine import speak, transcribe

# Parler
speak("Bonjour, je suis Gaia-Opal")

# Transcrire
result = transcribe("audio.wav")
print(result["text"])
```

---

## CLI

```bash
python voice_engine.py speak "Bonjour"
python voice_engine.py transcribe audio.wav
```

---

## Métriques

| Métrique | Objectif |
|----------|----------|
| Latence TTS | < 3s |
| Latence ASR | < 5s |
| Précision ASR | > 85% |
| Voix FR | ✅ SAPI5 FR |

---

*Document créé le 2026-09-06*
