---
tags: [gaia-supervisor, roadmap, milestones]
created: 2026-07-25
---

# Roadmap Gaia-Supervisor — M1 à M10

> Compagnon IA local, 100% offline, privacy-first. Priorité robustesse > performance brute.
> Tout sur disque local (C:\ vault code, D:\Gaia fonctionnement/données).

## M1 — Supervision caméra + vision ✅ LIVRÉ
- Flux MJPEG local (FFmpeg dshow → pipe → FastAPI)
- Vision @gemma4:12b (Ollama, RTX 4070 Ti)
- UI rétro sombre style Hermes, garde-fou anti-serveur-fantôme
- Tests : 8/8 verts (benchmark.py)

## M2 — Reconnaissance faciale ✅ LIVRÉ
- Option A2 : Haar (détection) + OpenCV DNN faceNet (embeddings 128-d)
- Clustering par individu, registry JSON sur D:\Gaia\faces\
- Eliian enregistré (référence + re-identification score 1.00)
- Venv isolé D:\Gaia\.venv (cv2 4.9 contrib, face_engine OK)

## M3 — Voix (STT/TTS local) 🔧 EN COURS
- STT : faster-whisper (CTranslate2, GPU RTX 4070 Ti)
- TTS : Piper ou Kokoro (offline, naturel)
- Wake-word : openWakeWord (démarre l'écoute sur mot-clé)
- Micro + enceintes, zéro cloud
- Pipeline : mic → STT → Ollama (qwen/nemotron) → TTS → enceintes

## M4 — Agent quotidien 📋
- Détection entrées/sorties (mouvement + visage)
- Agenda familial (JSON + LLM)
- Accompagnateur de projets perso
- Adapté à la personne (mémoire des préférences)

## M5 — Orchestration domotique 🔌
- Lier caméra/voix/IA aux objets (lumières, alertes)
- Home Assistant / n8n (optionnel, local)

## M6 — Mémoire & apprentissage 🧠
- Le compagnon apprend de tes retours
- RAG sur vault (nomic-embed + LLM)
- Personnalisation par individu (registry)

## M7 — Présence proactive & alertes ⚡
- Agit sans demande : alerte inconnu, rappel départ, résumé journée
- Moteur de règles (JSON)

## M8 — Multi-modalité & documents 📄
- Lit PDF/photos/notes (RAG vault)
- Extrait info vidéo (yt-dlp + Whisper)
- Docling + Stirling-PDF

## M9 — Sécurité défensive locale 🛡️
- Surveillance accès, détection intrusion réseau, verrouillage caméra, audit
- 100% défensif, jamais offensif

## M10 — Companion unifié (JARVIS-like) 🤖
- Une seule interface orchestre tout (voix + caméra + agenda + docs + sécu)
- API unifiée + companion mobile/tablette (Tailscale, pas d'ouverture de port)

## Ordre recommandé
M3 → M4 → M6 → M5 → M7 → M8 → M9 → M10

## Contraintes
- Aucune donnée externe (offline)
- Stockage lourd sur D:\Gaia (visages, archives, médias)
- Outils sécu = défensifs uniquement
