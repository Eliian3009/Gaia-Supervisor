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

## 🗺️ Feuille de route (M1 → M10)

| # | Fonctionnalité | État |
|---|---|---|
| M1 | Supervision caméra + vision (MJPEG/FFmpeg) | ✅ Livré |
| M2 | Reconnaissance faciale (Haar + faceNet) | ✅ Livré |
| M3 | Voix STT/TTS local (faster-whisper, Piper) | ✅ Livré |
| M4 | Agent quotidien (agenda, présence, accompagnateur) | ✅ Livré |
| M5 | Multi-caméra (MediaMTX RTSP/WebRTC) | ⏳ Reporté (matériel : 1 seule caméra) |
| M6 | Mémoire & apprentissage (RAG vault, par individu) | 📋 Planifié |
| M7 | Présence proactive & alertes (moteur de règles) | 📋 Planifié |
| M8 | Multi-modalité & documents (RAG PDF/photos) | 📋 Planifié |
| M9 | Sécurité défensive locale (audit, verrouillage) | 🔄 **En cours — Trust=0 fixes** |
| M10| Companion unifié type JARVIS (Tailscale) | 📋 Planifié |

## 🔒 Trust=0 Hardening (2026-08-03, commit 93cc8ad)

Correctifs sécurité **obligatoires** avant toute nouvelle fonctionnalité (règle REVUE-LOOP) :

| Item | Fichier | État |
|---|---|---|
| 1 | `apps/mail/panel.py` — `draft_id` extractible + `confirm_token` post-UI | ✅ Livré |
| 2 | `apps/base.py` — `_resolve_fallback` interdit `os.*` / `module.function` | ✅ Livré |
| 3a | `modules/network_devices.py` — Windows n'emprunte plus SIM | ✅ Livré |
| 3b | `apps/terminal/panel.py` — blocage outils mutatifs + `confirm_token` | 🔄 TeamA/TeamB en parallèle |
| 4a | `modules/email_client.py` — `confirm_send` exige HMAC token | 🔄 TeamA/TeamB en parallèle |
| 4b | `modules/oauth_qr.py` — stockage fail-closed (keyring→DPAPI→AES) | 🔄 TeamA/TeamB en parallèle |
| 5a | `core/confirm_tokens.py` — HMAC single-use centralisé | 🔄 TeamA/TeamB en parallèle |
| 5b | `os.py` — entrypoint unique `boot_os()` native_wait | 🔄 TeamA/TeamB en parallèle |
| 6a | `docs/ENTRYPOINTS.md` — doc points d'entrée | 🔄 TeamA/TeamB en parallèle |
| 6b | `Lancer-GaiaOpal-Avec-Ollama.bat` — lanceur PC + vérif Ollama | 🔄 TeamA/TeamB en parallèle |
| 6c | `Ensure-Ollama.ps1` — vérif service/process Ollama | 🔄 TeamA/TeamB en parallèle |
| 7 | `TEST_LOG.md` — entrée validation | 🔄 TeamA/TeamB en parallèle |
| 8 | `tests/test_review_fixes.py` — 17 tests régression | 🔄 TeamA/TeamB en parallèle |
| 9 | `scripts/bench_features.py` — benchmark SIM | 🔄 TeamA/TeamB en parallèle |

**Workflow** : 2 équipes parallèles (workspaces isolés `D:/Gaia/versions/teamA|teamB`)
- **TeamA** : copie conforme branche `cursor/maj1-trust0-fixes-4a04`
- **TeamB** : refactor propre norme Gaia (`gaia_common/gc.cfg`, imports lazy, pas chemins en dur)
- Départage → merge sur `Maj1`

## 🧱 Architecture

| Module | Rôle |
|---|---|
| `supervisor.py` | Serveur FastAPI + UI rétro sombre. Endpoints `/api/*` (devices, run, describe, faces, recognize, voice/*, agenda, agent/test). |
| `devices.py` | Énumération caméras (OpenCV dshow) + micros/enceintes (sounddevice). |
| `face_engine.py` | Haar (détection) + faceNet (embeddings 128-d) + clustering par individu. Seuil `COS_MATCH=0.60` (validé T12). |
| `voice_engine.py` | faster-whisper (STT) + Piper (TTS) + ajustement voix par retour. |
| `daily_agent.py` | Agenda JSON + agent LLM (M4). |
| `security_utils.py` | Garde-fou `safe_join()` (path-traversal : bloque `../`, absolu, null byte, symlink). |
| `face_config.py` | Config centralisée du seuil facial (valeurs validées par tests). |

## 🧪 Tests & qualité

Harnais Docker isolé (`tests/Dockerfile` : `python:3.11-slim` + `opencv-contrib-python==4.9.0.80`
== venv `D:\Gaia\.venv`) pour ne pas fuiter cv2 5.0 du venv Hermes.

- **Run élargi** : 24/24 PASS (sécu, M3 voix, vrai visage Eliian, calibrage seuil).
- **Run intégration** (inspiré Projet-JARVIS) : 42/42 PASS (backup intégrité, diag matériel,
  `rag_judge` isolé, skills injection, `safe_join` renforcé).
- **Lancer tous les tests** : `bash tests/run.sh`
- Journal de test vivant dans le vault Obsidian : `08-Tests/` (INDEX + Archives par type d'erreur).

> ⚠️ **Tous les tests sont AD-HOC** (relance Docker réelle), jamais une « suite green » continue.
> Les scripts de vérif temporaires (`%TEMP%/hermes-verify-*`) sont supprimés après preuve.
> Caméra / flux HLS live = marqués **MANUEL** (non automatisables en headless).

### Vérifications ad-hoc récentes (2026-08-03)

- **GaiaCurds** : raccourci bureau `GaiaCurds.lnk` → `GaiaCurds.bat` → `supervisor.py` (:8001) + UI → HTTP 200 (58KB).
- **Trust=0 items 1-3a** : mail draft_id, base fallback, wifi Windows — commit 93cc8ad, proofs ad-hoc passed.

## 🗺️ Phase 1 (reconnaissance intégrée)

La reco n'est plus un script séparé : `supervisor.py` lance un thread de fond
(`recognition_loop`) qui détecte le mouvement, capture la frame la plus claire (skip
frames sombres < 25 lux), et identifie les visages via `face_engine`. Routes :
`/api/faces` (auto), `/api/recognize` (force). UI : overlay « RECO » + bouton 👤 Reconnaître.

## 🚀 Démarrage (Windows)

Prérequis : Python 3.13 venv `D:\Gaia\.venv`, Ollama (gemma4 vision + LLM), FFmpeg, MediaMTX.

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

**Raccourcis bureau** :
- `GaiaCurds.lnk` → `GaiaCurds.bat` (lanceur propre :8001 + UI)
- `Gaia-Opal.lnk` → `Lancer-GaiaOpal.bat` (legacy, maintient)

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
- `security_utils.safe_join()` prêt à l'emploi si un endpoint sert des fichiers depuis `D:\Gaia`.
- Inspiration `THREAT_MODEL.md` (Odysseus) pour la M9 (audit, verrouillage caméra).
- **Trust=0** : confirmations HMAC single-use pour toute action mutative (wifi force, send mail, terminal tools).

## 💡 Inspirations (recherche)

- **Projet-JARVIS** (MIT, même ADN offline) : RAG auto-apprenant + `rag_judge` isolé,
  architecture hexagonale, skills injectables, backup intégrité → M4/M6/M7/M9.
- **Odysseus** (AGPL) : `THREAT_MODEL.md` (sécu défensive), launcher Windows portable → M9/M10.

## 📂 Arborescence

```
Gaia-Supervisor/
├── supervisor.py          # serveur FastAPI + UI
├── devices.py             # caméras / audio
├── face_engine.py         # Haar + faceNet
├── voice_engine.py        # STT/TTS
├── daily_agent.py         # agenda + agent LLM (M4)
├── security_utils.py      # garde-fou path-traversal
├── face_config.py         # config seuil facial
├── GaiaCurds.bat          # lanceur propre :8001 + UI (NOUVEAU)
├── Lancer-GaiaOpal.bat    # legacy launcher
├── tests/
│   ├── Dockerfile         # env test isolé (cv2 4.9)
│   ├── run.sh             # 1 cmd : build+run+rapport
│   └── unit_tests.py      # T1..T16 (42/42)
├── docs/
│   └── ENTRYPOINTS.md     # points d'entrée (en cours TeamA/TeamB)
├── core/
│   └── confirm_tokens.py  # HMAC single-use (en cours TeamA/TeamB)
├── scripts/
│   └── bench_features.py  # benchmark SIM (en cours TeamA/TeamB)
└── GAIA-Supervisor-Presentation.pdf
```

---

*Gaia-Supervisor v1.2-dev · Trust=0 hardening en cours · 100% local · aucune donnée externe*