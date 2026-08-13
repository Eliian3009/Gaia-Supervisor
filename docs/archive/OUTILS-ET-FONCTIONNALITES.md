---
tags: [gaia-supervisor, recherche, outils, roadmap]
created: 2026-07-25
---

# Outils & fonctionnalités utiles au projet Gaia-OS / Gaia-Opal

> **Note v1.0.0-opal :** orchestration principale = **`gaia_opal.py`** + ToolRegistry (`kernel/tool.py`), pas `supervisor.py` par défaut. Données sous **`GAIA_BASE`** (portable). Voir [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

> Compilation issue de recherches GitHub + outils IA open-source (100% local / privacy-first).
> Objectif : alimenter les Milestones M2 (reconnaissance), M3 (voix), M4 (agent quotidien) et l'orchestration future.

---

## 🤖 Tableau 1 — Fonctionnalités IA utiles pour ton projet (20)

| # | Fonctionnalité | Description | Pourquoi / Comment |
|---|---------------|-------------|-------------------|
| 1 | Détection objet temps réel | Frigate NVR (OpenCV+TF local) | 100% local, jamais dans le cloud — base M2/M4 |
| 2 | Reconnaissance faciale | Frigate+ / notre `face_engine` | « qui est là » — déjà en place côté M2 |
| 3 | STT local (GPU) | faster-whisper (CTranslate2) | Voix→texte sur ta RTX, zéro cloud — M3 |
| 4 | TTS local | Piper / Kokoro / KittenTTS | Texte→voix naturelle offline — M3 |
| 5 | Wake-word | openWakeWord | Démarre l'écoute sur mot-clé — M3 |
| 6 | LLM conversation | Ollama (qwen/nemotron) | Cerveau local déjà installé |
| 7 | RAG sur vault | nomic-embed + AnythingLLM | Le compagnon « connaît » tes notes |
| 8 | Agent JARVIS-like | AIlice (local general-purpose) | Exécution de tâches sur ton PC |
| 9 | Recherche profonde | Local Deep Research | Synthèse via tes LLM locaux |
| 10 | Assistant code | Continue.dev / Tabby | Code assisté local (dev futurs projets) |
| 11 | Diarization | who-speaks | Distinguer plusieurs voix |
| 12 | Semantic search footage | Frigate | « montre-moi quand Paul est arrivé » |
| 13 | Zones + alertes | Frigate zones | Alerte entrée/sortie par zone — M4 |
| 14 | Automatisation | Home Assistant | Orchestre lumières/prises/alertes |
| 15 | Vision multimodale | gemma4:12b | Déjà dans ton superviseur |
| 16 | Agenda familial | à construire (LLM+JSON) | M4 — « rappelle-moi X » |
| 17 | Détection entrées/sorties | mouvement+visage | M4 — cœur de ton agent quotidien |
| 18 | Voice cloning local | Pocket-TTS | Voix personnalisée offline |
| 19 | Document Q&A | Docling + LLM | Pose des questions sur tes PDF |
| 20 | Orchestration agent | `gaia_opal.py` + ToolRegistry (`kernel/tool.py`) | Hub natif ; `supervisor.py` = web legacy opt-in |

---

## 🛠️ Tableau 2 — Outils de création / édition / conversion (20)

| # | Outil | Description | Pourquoi / Comment |
|---|-------|-------------|-------------------|
| 1 | **yt-dlp** | Téléchargement YouTube sans pub | Base : `yt-dlp URL` → vidéo/audio local |
| 2 | Open Video Downloader | UI graphique pour yt-dlp | Pas de ligne de commande pour toi |
| 3 | Stirling-PDF | Édition/convert/sign PDF local | #1 GitHub PDF, auto-hébergé |
| 4 | PdfDing | Gestionnaire/viewer PDF | Centralise tes PDF |
| 5 | Paperless-ngx | Gestion docs + OCR | Tes papiers indexés et cherchables |
| 6 | Docling | Convertit doc→Markdown | Pour nourrir le LLM/RAG |
| 7 | Pandoc | Conversion tous formats | MD↔DOCX↔PDF↔HTML |
| 8 | Whisper | Audio→texte | Sous-titres / transcription réunions |
| 9 | Piper | Texte→audio | Voix du companion (M3) |
| 10 | ffmpeg | Transcodage vidéo | Déjà dans ton projet (flux caméra) |
| 11 | HandBrake | Compression vidéo GUI | Archive familiale légère |
| 12 | OBS Studio | Capture écran/caméra | Créer tutos ou enregistrer |
| 13 | Kokoro / KittenTTS | TTS qualité | Voix naturelle alternative |
| 14 | Vosk | STT offline léger | Fallback STT si Whisper lourd |
| 15 | Pipecat | Pipeline voix modulaire | Brider STT+LLM+TTS proprement |
| 16 | Obsidian | Notes liées | Ton vault (déjà) |
| 17 | n8n | Workflows no-code | Automatise tâches entre outils |
| 18 | ComfyUI | Génération image local | (SDXL) si tu veux images |
| 19 | LocalAI | Serveur unifié modèles | Une API pour tous tes LLM/embeddings |
| 20 | Whisper+FFmpeg | Extrait audio vidéo | « donne-moi la transcri de cette vidéo » |

---

## 🧩 Tableau 3 — Orchestration des futurs projets (20)

| # | Outil | Rôle | Pourquoi / Comment |
|---|-------|------|-------------------|
| 1 | Git + GitHub | Versioning | Déjà fait (Eliian3009) |
| 2 | Docker / Docker Compose | Conteneurs isolés | Chaque outil = 1 conteneur, pas de conflit |
| 3 | Portainer | UI Docker | Gère tes conteneurs sans CLI |
| 4 | n8n | Automatisation | Lie caméra→LLM→notification |
| 5 | Home Assistant | Hub domotique | Le « cerveau » maison |
| 6 | Frigate | Caméras/NVR | Détection locale |
| 7 | Ollama | LLM local | Ton moteur IA |
| 8 | LocalAI | Multi-modèles | Remplace/étend Ollama si besoin |
| 9 | Prometheus + Grafana | Monitoring | Voir si tout tourne (CPU/GPU) |
| 10 | Uptime Kuma | Monitoring uptime | Alerte si un service tombe |
| 11 | Nginx Proxy Manager | Reverse proxy | 1 port pour tous tes services |
| 12 | Tailscale | VPN maillé | Accès sûr depuis l'extérieur (sans ouvrir ports) |
| 13 | Cloudflare Tunnel | Accès distant sécurisé | Alternative à Tailscale |
| 14 | Vaultwarden | Mots de passe | Tes secrets locaux (PAT GitHub, etc.) |
| 15 | BookStack | Wiki docs | Doc technique de tes projets |
| 16 | Trilium | Notes hiérarchiques | Alternative/complement Obsidian |
| 17 | Calibre | Bibliothèque e-book | Gère tes livres/PDF |
| 18 | Navidrome | Musique | Ta musique en self-host |
| 19 | Jellyfin | Médias | Films/photos en local |
| 20 | Stirling + Paperless | Docs house | Ton « bureau » numérique privé |

---

## Notes de tri (priorité robustesse > perf, 100% local)

- Les outils marqués M3/M4 sont déjà ciblés dans la roadmap Gaia-Supervisor.
- Tout doit rester offline (aucun appel cloud sauf install initiale des poids).
- Stockage lourd (visages, archives, médias) sur D:\Gaia ; code sur C:\ (vault).
