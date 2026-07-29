# 🚀 Roadmap M3, M4, M6 — Gaia-Supervisor

> Dernière MAJ : Phase 1 (recognition) testée, M3-4-6 à planifier

## 📊 État actuel du projet

| Composant | Statut | Notes |
|-----------|--------|-------|
| **M1** | ✅ Livré | Serveur MJPEG + UI Hermes style |
| **M2** | ✅ Livré | Reconnaissance faciale (Eliian enregistré) |
| **Phase 1** | ⚠️ Testé | Détection OK, `/api/recognize` fonctionnel (frames claires) |
| **M3 - STT/TTS** | ❌ À faire | whisper.cpp / Piper locaux |
| **M4 - Agent quotidien** | ❌ À faire | Agenda, détection présence |
| **M6 - PyQt6** | ❌ À faire | App .exe multi-onglets |

---

## 🗓️ M3 — Voix locale (STT + TTS)

### Objectif
- **STT** : Reconnaissance vocale → texte (whisper.cpp local)
- **TTS** : Texte → voix (Piper local)
- Aucune dépendance cloud

### Fichiers à créer/modifier
1. `modules/voice_stt.py` — whisper.cpp wrapper
2. `modules/voice_tts.py` — Piper wrapper
3. `supervisor.py` — routes `/api/stt`, `/api/tts`
4. UI : bouton micro + affichage texte

### Dépendances
```bash
uv pip install --python "D:\Gaia\.venv\Scripts\python.exe" faster-whisper  # ou whisper.cpp
# Piper : téléchargement modèles vocaux (ex: fr-FR)
```

### Planning
- [ ] 1. Analyser les modèles STT disponibles (faster-whisper, whisper.cpp)
- [ ] 2. Créer `voice_stt.py` (capture micro → texte)
- [ ] 3. Télécharger modèles Piper FR
- [ ] 4. Créer `voice_tts.py` (texte → audio)
- [ ] 5. Routes API + UI

---

## 🗓️ M4 — Agent quotidien

### Objectif
Agent IA qui gère :
- **Agenda** : création, consultation, rappels
- **Présence** : détection entrées/sorties (caméra + voix)
- **Routine** : tâches récurrentes (matin, midi, soir)

### Fichiers à créer/modifier
1. `modules/daily_agent.py` — logique agent
2. `modules/contextual_voice.py` — voice UI (existant)
3. `supervisor.py` — route `/api/daily` + widget agenda

### Planning
- [ ] 1. Conception du modèle de données (agenda, tâches)
- [ ] 2. Agent de base (rappel quotidien)
- [ ] 3. Intégration voix (M3)
- [ ] 4. Widget agenda dans UI

---

## 🗓️ M6 — Interface PyQt6 desktop

### Objectif
Application `.exe` autonome avec :
- Onglets : Supervision, Domotique, Mémoire, Réseau, Agenda, Voix
- Intégration du serveur FastAPI en backend
- Icône/bare de tâches Windows

### Fichiers
- `deploy_exe.py` — PyInstaller (existant)
- `gaia_app.py` — PyQt6 (existant)
- `modules/` — extensions pour PyQt6

### Planning
- [ ] 1. Nettoyer `gaia_app.py` (rendre plus simple)
- [ ] 2. Ajouter onglet "Reconnaissance" (Phase 1)
- [ ] 3. Ajouter onglet "Voix" (M3)
- [ ] 4. Build .exe avec PyInstaller
- [ ] 5. Test sur Windows

---

## 🔗 Dépendances entre phases

```
M3 (STT/TTS) ───┐
                ├──> M4 (Agent quotidien)
M4 (Agent) ──────┘
                └──> M6 (Qt6)

M6 (Qt6) = UI principale qui intègre tout le reste
```

---

## 📌 Prochaines actions

1. **Phase 1** : Optimiser `_frame_for_reco()` pour capturer la frame la plus lumineuse (contournement frames noires)
2. **M3** : Commencer par whisper.cpp (STT) – modèle léger `tiny` ou `base`
3. **M4** : Modèle d'agenda simple (JSON) avant l'agent IA

---

## 📁 Fichiers de suivi

- `PHASE1-ROADMAP.md` — Phase 1 (détection)
- `M3-ROADMAP.md` — Voix locale (STT/TTS)
- `M4-ROADMAP.md` — Agent quotidien
- `M6-ROADMAP.md` — PyQt6 desktop