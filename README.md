# ▌GAIA·SUPERVISOR

Compagnon IA **local**, **100% offline**, privacy-first. Surveillance par caméra, vision par IA,
reconnaissance faciale, voix (STT/TTS) et agent quotidien — tout tourne sur ta machine, aucune
donnée ne sort.

> Présentation PDF : [`GAIA-Supervisor-Presentation.pdf`](GAIA-Supervisor-Presentation.pdf)

## ✨ Principes

- **100% OFFLINE** — aucun appel cloud, modèles sur disque (`D:\Gaia`).
- **Robustesse > performance** — pensé pour tourner sans bug.
- **Sécurité défensive** uniquement (jamais offensif).
- **Localisable** — fonctionne depuis `D:\Gaia` / clef USB.

## 🗺️ Feuille de route (M1 → M11)

| # | Fonctionnalité | État |
|---|---|---|
| M1 | Supervision caméra + vision (MJPEG/FFmpeg) | ✅ Livré |
| M2 | Reconnaissance faciale (Haar + faceNet) | ✅ Livré |
| M3 | Voix STT/TTS local (faster-whisper, Piper) | ✅ Livré |
| M4 | Agent quotidien (agenda, présence, accompagnateur) | ✅ Livré |
| M5 | Multi-caméra (MediaMTX RTSP/WebRTC) | ⏳ Reporté (matériel : 1 seule caméra) |
| M6 | Interface PyQt6 desktop (.exe) — **Gaia-Opal** | ✅ Livré |
| M7 | Présence proactive & alertes (moteur de règles) | ✅ Livré |
| M8 | Multi-modalité & documents (RAG PDF/photos) | 📋 Planifié |
| M9 | Sécurité défensive locale (audit, verrouillage) | 📋 Planifié |
| M10 | Companion unifié type JARVIS (Tailscale) | ✅ Livré (`gaia_agents.py`) |
| M11 | Mémoire & apprentissage (RAG vault, par individu) | ✅ Livré (`memory_store`, `rag_docs`, `rag_judge`) |

> Dernière synchro : 2026-08-01 — restructuration UI (`ui/`), 34 corrections Nemotron appliquées,
> build EXE mis à jour (`build_opal.spec` bundlise `ui/`). Voir commit `5b6cbf0`.
> Nouveaux modules : `ui/` (package UI propre), `ui/widgets/crt.py` (MonitorStack).

## 🛠️ ToolRegistry & Applications

Ga-ia expose **151 outils** (138 utiles, 14 catégories + symboles stdlib captés par
introspection) via `kernel/tool.py` (ToolRegistry unifié). Auto-découverts depuis
`modules/` + `kernel/` au boot. Inventaire complet dans `REGISTRE.md`.

`apps/registry.py` regroupe ces outils en **23 applications** logiques (9 familles) :
Sécurité & Réseau, Vision & Présence, Agent & Autonomie, Communication & Email,
Créatif & Rêves, Code & Dev, Système & Énergie, Recherche & GitHub, Création 3D.

Le chat Ga-ia (LLM `nemotron-nano:9b` local) comprend le langage courant et déclenche
les outils via **function-calling par dispatch prompt** (`core/function_calling.py`) :
le modèle émet `<<TOOL:{"name":...,"args":...}>>`, le backend exécute via le ToolRegistry
(ex: « fais-moi un STL de support téléphone » → `generate`).

## 🧱 Architecture

| Module | Rôle |
|---|---|
| `supervisor.py` | Serveur FastAPI + UI rétro sombre. Endpoints `/api/*` (devices, run, describe, faces, recognize, voice/*, agenda, agent/test). |
| `gaia_opal.py` | **Entry point mince** de l'app desktop Gaia-Opal — importe `ui.main_window.GaiaOpalWindow`. Toute l'UI vit dans le package `ui/` (voir ci-dessous). Build one-folder `.exe` via `build_opal.spec`. |
| `gaia_app.py` | App PyQt6 desktop autonome (legacy) — embarque le serveur en thread local, UI native (onglets + Cube home). |
| `gaia_chat.py` | Panneau Chat Ga-ia — LLM naturel (Ollama) + ToolRegistry, function-calling. |
| `apps/registry.py` | Mapping outils → 23 applications logiques (9 familles). |
| `ui_cube.py` | UI cinématique Cube (simulation 2.5D QPainter). |
| `bootstrap.py` | Injecte `core/` + `modules/` + `kernel/` dans `sys.path` — à importer en tout 1er. |
| `core/env_guard.py` | Garde-fou runtime (M0) : force cv2 4.9 / purge la fuite `PYTHONPATH`. |
| `core/gaia_common.py` | Source unique de config (`cfg`) + contrat API (`ok`/`err`) + client Ollama résilient. |
| `core/security_utils.py` | Garde-fou `safe_join()` (path-traversal). |
| `core/face_config.py` | Config centralisée du seuil facial (valeurs validées par tests). |
| `kernel/tool.py` | ToolRegistry unifié — 133 outils, 14 catégories, auto-découverte. |
| `modules/devices.py` | Énumération caméras (OpenCV dshow) + micros/enceintes (sounddevice). |
| `modules/face_engine.py` | Haar (détection) + faceNet (embeddings 128-d) + clustering par individu. Seuil `COS_MATCH=0.60`. |
| `modules/voice_engine.py` | faster-whisper (STT) + Piper (TTS) + ajustement voix par retour. |
| `modules/daily_agent.py` | Agenda JSON + agent LLM (M4). |
| `modules/network_devices.py` | WiFi (connect/disconnect/scan) + **Bluetooth** (`bt_connect`/`bt_disconnect`) + détection intrusions. |
| `modules/cam_ext.py` | **Caméra distante comme extension** — reflash firmware signé + injection d'extension Python sandboxée (AST-verify) pilotable à distance. |
| `modules/gaia_agents.py` | AgentCoordinator (M10 JARVIS) — routeur nemotron + 5 agents (cyber/vision/domotique/agenda/voice). |
| `modules/memory_store.py` | Mémoire RAG vectorielle par individu (M11). |
| `modules/gaia_*.py` | Agents (mesh, offload, 3d, dreams, notify, coder, sim, standardizer, agents…). |

## 🧪 Tests & qualité

Harnais Docker isolé (`tests/Dockerfile` : `python:3.11-slim` + `opencv-contrib-python==4.9.0.80`
== venv `D:\\Gaia\\.venv`) pour ne pas fuiter cv2 5.0 du venv Hermes.

- **Run élargi** : 24/24 PASS (sécu, M3 voix, vrai visage Eliian, calibrage seuil).
- **Run intégration** (inspiré Projet-JARVIS) : 42/42 PASS (backup intégrité, diag matériel,
  `rag_judge` isolé, skills injection, `safe_join` renforcé).
- **Lancer tous les tests** : `bash tests/run.sh`
- Journal de test vivant dans le vault Obsidian : `08-Tests/` (INDEX + Archives par type d'erreur).

> ⚠️ **Tous les tests sont AD-HOC** (relance Docker réelle), jamais une « suite green » continue.
> Les scripts de vérif temporaires (`%TEMP%/hermes-verify-*`) sont supprimés après preuve.
> Caméra / flux HLS live = marqués **MANUEL** (non automatisables en headless).

### Vérifications ad-hoc récentes (2026-07-28, commit 0572e1f)
- **Phase 1** : `/api/recognize` → webcam luminance 106, 2 visages détectés (Eliian enregistré).
- **M3 TTS** : Piper FR lit un texte → 4.1 s audio généré et joué.
- **M3 STT** : faster-whisper transcrit le wav TTS → « Bonjour, je m'appelle Elian... ».
- **M4** : PresenceTracker (enter après 3 s, leave après 45 s), agenda 13 entrées, `agenda_due_now` OK.

## 🗺️ Phase 1 (reconnaissance intégrée)

La reco n'est plus un script séparé : `supervisor.py` lance un thread de fond
(`recognition_loop`) qui détecte le mouvement, capture la frame la plus claire (skip
frames sombres < 25 lux), et identifie les visages via `face_engine`. Routes :
`/api/faces` (auto), `/api/recognize` (force). UI : overlay « RECO » + bouton 👤 Reconnaître.

## 🚀 Démarrage (Windows)

Prérequis : Python 3.11 venv `D:\Gaia\.venv`, Ollama (gemma4 vision + LLM), FFmpeg, MediaMTX.

```bash
# 1. (optionnel) Ollama prêt
ollama pull gemma4:12b
ollama pull qwen2.5:7b   # ou nemotron

# 2. lancer le superviseur dans le venv Gaia (cv2 4.9)
D:\Gaia\.venv\Scripts\python.exe supervisor.py
# -> http://127.0.0.1:8001

# 3. (automatique au login Windows) raccourci dans
#    %APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\
```

> ⚠️ **Fuite `PYTHONPATH` (important)** : si tu lances `supervisor.py` depuis un
> autre interpréteur (ex. le venv Hermes qui expose `cv2 5.0`), `face_engine`
> casse (« No module named cv2 » ou version incompatible). `core/env_guard.py`
> (importé en tout 1er dans `supervisor.py` / `gaia_app.py`) **détecte et bloque**
> ce cas : il vide `PYTHONPATH` et te propose la commande de lancement propre
> (venv `D:\Gaia\.venv`, `PYTHONPATH` vide) puis quitte — relance avec la bonne
> commande. En résumé : toujours lancer via `D:\Gaia\.venv\Scripts\python.exe`.

Le serveur refuse de démarrer si le port `8001` est déjà pris (pas d'auto-kill) :
`tuez le PID affiché manuellement, puis relancez.`

## 🔌 Réseau & lien Mini-PC (RJ45, exclusif)

La liaison entre cette machine (puissance) et le Mini-PC (tête) se fait **uniquement
par câble RJ45 direct** (adaptateur « Lien direct mini pc », Realtek 2.5GbE). Aucun Wi-Fi.

| Rôle | Machine | IP fixe (sous-réseau `/24`) |
|------|---------|------------------------------|
| Puissance | Cette machine | `10.0.0.1` |
| Tête | Mini-PC | `10.0.0.2` |

### Partage de fichiers (GaiaShare)
- Partage SMB `GaiaShare` → `D:\Gaia\share` (lecture « Tout le monde »).
- Créé via `Make-Share.ps1` (admin) ; ouverture firewall via `Configure-Puissance.ps1` (admin).
- Le Mini-PC mappe `\\10.0.0.1\GaiaShare` en lecteur `G:` (script USB ci-dessous).

### Clé USB auto-lien (pour le Mini-PC)
Les fichiers suivants se copient à la racine d'une clé USB :
- `Link-MiniPC.ps1` — configure l'IP RJ45 du Mini-PC (`10.0.0.2`), ouvre le firewall
  (partage SMB + ports Steam Remote Play `27036`/`27015`), mappe `GaiaShare`, teste le lien.
- `startup.bat` — lance `Link-MiniPC.ps1` en **administrateur** (UAC). Compatible PowerShell 5.1.
- `autorun.inf` — auto-run si le système l'autorise.

```bat
rem Sur le Mini-PC : brancher la clé, lancer startup.bat (admin), cliquer Oui (UAC).
rem Le script fixe 10.0.0.2, ouvre les ports, mappe G: et ping 10.0.0.1.
```

> ⚠️ Topologie à jour (2026-07-28) : les anciennes IP `192.168.2.x` de la mémoire sont
> **obsolètes** — le lien direct utilise `10.0.0.x`.

## 🔒 Sécurité défensive

- Aucun endpoint ne sert un fichier utilisateur → pas de vulnérabilité path-traversal exposée.
- `security_utils.safe_join()` prêt à l'emploi si un endpoint sert des fichiers depuis `D:\\Gaia`.
- Inspiration `THREAT_MODEL.md` (Odysseus) pour la M9 (audit, verrouillage caméra).

## 🖥️ Build EXE (Gaia-Opal)

L'app desktop est buildée en one-folder via PyInstaller :

```bat
rem Depuis le venv D:\Gaia\.venv (Python 3.11)
pyinstaller build_opal.spec --noconfirm --clean
rem -> dist\Gaia-Opal\Gaia-Opal.exe
```

- `build_opal.spec` est **versionné** (source de build) : il bundlise `ui/` (package UI),
  exclut `cv2/torch/piper` (lourds, chargés lazy au runtime) et les DLLs VC++ (fournies par
  Windows → évite `EXIT=127`).
- L'EXE démarre sans fenêtre console visible (boot cache) ; GUI PyQt6 en séparé.
- Test terrain : double-clic `dist\Gaia-Opal\Gaia-Opal.exe` (besoin d'une session graphique
  réelle — le rendu headless segfault silencieusement par manque de DISPLAY).

## 🤖 Revue code (Nemotron Ultra)

Revue complète du projet par Nemotron Ultra (cloud OpenRouter), pilotée par
`review_full_run.py` (lot filtré : retire `ui/` déjà propre, dédoublonne, tri P0
stabilité/structure, prompt stabilité-first). 34 corrections appliquées (bootstrap PyInstaller,
`kernel/node.py` import manquant + IPs en dur, `core/security_utils.py` symlink realpath/abspath,
`core/models_config.py` deepseek_base, chemins/IP → `gaia_common.cfg`). `learning_log.py` et
`gaia_common.py` déjà corrigés à la main (versions supérieures au fix Nemotron → gardées).



- **Projet-JARVIS** (MIT, même ADN offline) : RAG auto-apprenant + `rag_judge` isolé,
  architecture hexagonale, skills injectables, backup intégrité → M4/M6/M7/M9.
- **Odysseus** (AGPL) : `THREAT_MODEL.md` (sécu défensive), launcher Windows portable → M9/M10.

## 📂 Arborescence

```text
Gaia-Supervisor/
├── supervisor.py          # serveur FastAPI + UI web (entry point)
├── gaia_opal.py           # entry point mince Gaia-Opal -> ui.main_window
├── gaia_app.py            # app PyQt6 desktop autonome (legacy)
├── gaia_chat.py           # panneau Chat Ga-ia (LLM + ToolRegistry)
├── ui_cube.py             # UI cinematique Cube
├── bootstrap.py           # injecte core/ + modules/ + kernel/ dans sys.path
├── build_opal.spec        # spec PyInstaller (source de build EXE, versionne)
├── apps/                  # registry.py (23 apps / 9 familles)
├── core/                  # coeur (gaia_common, security_utils, face_config, env_guard, ...)
├── kernel/                # noyau (tool.py ToolRegistry, service, eventbus, node, gaia, ...)
├── modules/               # devices, face_engine, voice_engine, daily_agent, network_devices,
│                         #   cam_ext, gaia_agents, memory_store, gaia_* ...
├── ui/                    # UI package (restructuration propre, 1 fichier = 1 panneau)
│   ├── themes.py          # THEMES source unique + get_t/set_theme/apply_theme_opal
│   ├── main_window.py     # GaiaOpalWindow (layout ActivityBar|Side|Splitter[Main|Preview])
│   ├── activity_bar.py    # barre gauche (modules) + ClusterDots
│   ├── sidebar.py         # panneau lateral (titre + liste + cluster)
│   ├── preview.py         # PreviewPane repliable
│   ├── widgets/crt.py     # MonitorStack (ressources + 4 CRT cathodiques + 2 MIC, bas-droite)
│   └── panels/            # dashboard, agenda (calendrier), camera, voice, presence,
│                         #   network, terminal, files, placeholder, base (PanelBase)
├── tests/
│   ├── Dockerfile         # env test isolé (cv2 4.9)
│   ├── run.sh             # 1 cmd : build+run+rapport
│   └── unit_tests.py      # T1..T16 (42/42)
├── static/                # UI web (index.html, assets)
└── GAIA-Supervisor-Presentation.pdf
```

---

*Gaia-Supervisor v1.3 · 100% local · 151 outils (138 utiles) · 23 apps · aucune donnée externe*