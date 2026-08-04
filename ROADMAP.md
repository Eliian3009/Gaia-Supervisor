# 🗺️ ROADMAP GAIA-SUPERVISOR — Architecture Distribuée Locale & Privée

> **⚠️ DOCUMENT HISTORIQUE** — milestones M1–M20 (ère web/`gaia_app`/`supervisor` first).  
> **État livré v1.0.0-opal :** [`ETAT-PROJET.md`](ETAT-PROJET.md) · [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · entry **`gaia_opal.py`** · **21 apps** · web **opt-in**.

> **Philosophie** : 100% local, offline-first, Trust=0, PowerShell 5.1 natif, `.exe` one-click.
> **Hardware** : Puissance (RTX 4070 Ti, Core Ultra 7) ↔ Mini-PC Tête (Ryzen 9 8845HS + 780M, 16 Go) ↔ Écran Tactile (i7 8gen, UI only) ↔ iPhone (Tailscale + ntfy).
> **Lien** : RJ45 direct `10.0.0.1` ↔ `10.0.0.2` (gateway VIDE) — WiFi fallback `192.168.2.x`.

---

## 🎨 THÈME 1 : FONDATIONS & NORMES (M1–M5) — *Socle technique*

| # | Milestone | Description Détaillée | Livrables Clés |
|---|-----------|----------------------|----------------|
| **M1** | **Vision MJPEG + VLM** | Stream caméra Mini-PC → Puissance via HTTP MJPEG. Inférence `gemma4:12b` (vision) sur 4070 Ti pour description scène, VQA. Zero inférence sur Mini-PC (780M). | `presence.py` (scan_loop), `/api/vision/analyze`, `gemma4:12b` pullé |
| **M2** | **Reconnaissance Faciale Locale** | `face_engine.py` : Haar cascade (détection) + OpenFace/InsightFace (embeddings 128-d). Enregistrement live « Eliian » score 0.96. Pas de cloud, pas de dlib (Windows). | `face_engine.py`, `faces/embeddings.pkl`, UI enregistrement |
| **M3** | **Mémoire RAG Persistante** | `memory_store.py` : nomic-embed-text + FAISS (D:\Gaia\memory). API `search(q,k)`, `add(text,meta)`, `get_profile(name)`. Learning log append-only. | `memory_store.py`, `D:\Gaia\memory\index.faiss`, `learning_log.jsonl` |
| **M4** | **Superviseur + HUD PyQt6** | `supervisor.py` (entry point, threads: camera, API, agent_loop). `gaia_app.py` : HUD cube 3D matplotlib + onglets Caméra/Visages/Mémoire/Agenda/Courriel/Rêves. `bootstrap.py` injecte `core/` + `modules/` dans `sys.path`. | `supervisor.py`, `gaia_app.py`, `bootstrap.py`, `ui_cube.py` |
| **M5** | **Config Unique + Conventions** | `gaia_common.py` : **source unique** `load_cfg()` → `D:\Gaia\config\gaia.json`. Contrat API `ok()`/`err()`. `ollama_chat()` unifié (format OpenAI). `CONVENTIONS.md` : 10 règles (KEYWORDS, `_agent_*`, `_DISPATCH`, pas de chemins/IP/ports en dur). | `gaia_common.py`, `CONVENTIONS.md`, `D:\Gaia\config\gaia.json` |

---

## 🧩 THÈME 2 : MODULARITÉ & DISTRIBUTION (M6–M10) — *Architecture propre & mesh*

| # | Milestone | Description Détaillée | Livrables Clés |
|---|-----------|----------------------|----------------|
| **M6** | **Routers Modulaires + Watchdog** | FastAPI routers 분리 : `/api/vision`, `/api/faces`, `/api/memory`, `/api/presence`, `/api/alerts`. Watchdog FFmpeg (relance auto si stream mort). Variable `GAIA_BASE` (override `D:\Gaia`). Présence → ntfy push (entrée/sortie/visage inconnu). | `routers/*.py`, `watchdog_ffmpeg.py`, `alerts.py`, `gaia.json:GAIA_BASE` |
| **M7** | **Présence Intégrée (Thread Natal)** | `presence.py` lancé **au démarrage** dans `supervisor.py` via `threading.Thread(target=scan_loop, daemon=True)`. Détection mouvement + visage → événement → `alerts.send_ntfy()`. Boucle 1 fps, buffer circulaire 30s. | `supervisor.py:scan_loop thread`, `presence.py:scan_loop()`, `alerts.py` |
| **M8** | **Mesh Discovery & Best-Node** | `gaia_mesh.py` : `Mesh.discover()` ping nœuds `nodes.json` via Ollama `/api/tags`. `best_node(role)` retourne nœud « puissance » vivant, fallback local. `ollama_base_for(role)` injecte URL Ollama correcte dans `gaia_common`. Heartbeat thread + callback changement état. | `gaia_mesh.py`, `nodes.json` (clé USB + D:\Gaia\config), `gaia_common:ollama_base_for()` |
| **M9** | **Bootstrap Clé USB (Admin, Non-Bloquant)** | `gaia-setup.ps1` **PowerShell 5.1 unique** (remplace `.bat` fragile). Lance **en Admin** sur Mini-PC : scan config + log historique (`gaia/logs/setup-history.log`) + IP fixe RJ45 `New-NetIPAddress` + DNS + **ping confirm** `Test-Connection 10.0.0.1` + test Ollama non-bloquant + écrit `ollama_base` dans `gaia.json` + lance `.exe`. **Non-bloquant** : même si liaison HS, config injectée (évite IP statique WiFi résiduelle). Recopie `.exe` sur clé APRÈS rebuild. | `gaia-setup.ps1`, `gaia/nodes.json`, `gaia/README-BOOTSTRAP.md`, `F:\gaia\bin\Gaia-Supervisor.exe` |
| **M10** | **MCP Server/Client (Protocole Standard)** | **Puissance (Server:8001/mcp)** : `FastMCP` expose `rag_search`, `generate_response`, `evaluate_answer`, `face_recognize`, `get_config`. **Mini-PC/Écran (Clients)** : `GaiaMCPClient` (SSE) appelle outils distants. Auth HMAC partagé via `gaia.json:mcp_secret`. Fallback local si MCP down (qwen2.5:3b + RAG local). Rate limit token bucket. | `modules/mcp_server.py`, `modules/mcp_client.py`, `gaia.json:MCP_*` |

---

## 🤖 THÈME 3 : AUTONOMIE & BOUCLES AGENTIQUES (M11–M15) — *Intelligence opératoire*

| # | Milestone | Description Détaillée | Livrables Clés |
|---|-----------|----------------------|----------------|
| **M11** | **Télémétrie & Observabilité** | Métriques structurées `learning_log.jsonl` : tokens in/out, latence, GPU VRAM/RAM, coûts énergétiques estimés, succès/échec actions, scores auto-éval. Dashboard `/api/telemetry` + export Prometheus/Grafana local. | `modules/telemetry.py`, `/api/telemetry`, `learning_log.jsonl` enrichi |
| **M12** | **Sauvegarde & Continuité** | Git auto-commit `D:\Gaia\config` + `D:\Gaia\memory` (changements). State persistant `supervisor_state.json` (session_id, plan en cours, historique actions). Rollback 1-clic via tag Git. Backup clé USB incrémental (rsync/robocopy). | `scripts/backup.ps1`, `supervisor_state.json`, Git hooks |
| **M13** | **Multi-Profils Utilisateur** | `profiles.yaml` : plusieurs identités (Julien, Famille, Invité). Switch à chaud via API `/api/profile/switch` → recharge `gaia.json` (modèles, seuils, ntfy_topic, prompts). Isolation mémoire RAG par profil (namespace FAISS). | `profiles.yaml`, `/api/profile/*`, `gaia_common:load_profile()` |
| **M14** | **Boucle Autonomie Complète (Observer→Reason→Act→Verify)** | **`agent_loop.py`** : `GaiaAgentLoop` (dataclasses `Observation`, `Action`, `Plan`, `AgentState`). Cycle : `observe()` → `reason(goal)` (LLM + CoT + RAG context) → `act()` (MCP tools + locaux) → `verify()` (**Juge/Avocat/Évaluateur** via `auto_eval.py`). Max 3 itérations, budget tokens, escalation humaine. Intégré dans `supervisor.py` thread `autonomy_loop`. | `modules/agent_loop.py`, `modules/auto_eval.py`, `supervisor.py:autonomy_thread` |
| **M15** | **Build .exe One-File + Déploiement OTA** | PyInstaller `--onefile` + `--noconsole` + `--add-data` pour `D:\Gaia\config`, `D:\Gaia\prompts`, `D:\Gaia\faces`. Updater : check GitHub Releases (private) → download → verify hash → replace atomic → restart. Launcher `start_gaia.bat` : démarre Ollama + Supervisor:8001 + Preview:8011 + ouvre navigateur. | `build_exe.ps1`, `start_gaia.bat`, `dist/Gaia-Supervisor.exe`, GitHub Actions (build) |

---

## 🌐 THÈME 4 : MESH MULTI-NŒUDS & VISION LOURDE (M16–M17) — *Scaling horizontal*

| # | Milestone | Description Détaillée | Livrables Clés |
|---|-----------|----------------------|----------------|
| **M16** | **Mesh 3 Nœuds Opérationnel** | **Nœud Puissance** (4070 Ti) : Orchestrateur, LLM lourds (gemma4:12b, qwen2.5:14b), RAG central, MCP Server, Évaluateur final. **Nœud Mini-PC** (780M) : Tête pensante always-on, capture caméra MJPEG, Juge/Avocat légers (qwen2.5:3b), actions locales (Hue, ntfy), MCP Client. **Nœud Écran Tactile** (i7 8gen) : UI only (gaia_app.py), zéro calcul, MCP Client pour ressources/prompts, affichage résultats. Discovery auto via `nodes.json` + mDNS. Failover : Mini-PC repasse en local (780M) si Puissance down. | `gaia_mesh.py` complet, `nodes.json` 3 nœuds, `gaia_common:best_node()`, `gaia_common:ollama_base_for()` |
| **M17** | **Vision Avancée sur 4070 Ti (Gemma4 + YOLO + Video-LLaVA)** | Pipeline vision **exclusivement Puissance** :<br>1. **Capture** : Mini-PC → MJPEG 1080p/30fps → Buffer circulaire 30s @1fps (Puissance).<br>2. **Scene Understanding** : `gemma4:12b` (vision) sur frame unique / fenêtre → JSON structuré `{objects, actions, scene_type, confidence, description}` → indexé RAG visuel (nomic-embed-text).<br>3. **Détection Temps Réel** : YOLOv8n/YOLO-World ONNX Runtime CUDA (~5ms/frame) → BBox + tracking ID → événements `person_entered`, `object_left`, `fall_detected` → alertes ntfy.<br>4. **Compréhension Vidéo** : Fenêtre glissante 30s → échantillonnage 2fps → Video-LLaVA / MoViNet → résumé actions → indexé RAG pour requêtes temporelles (« Qu'a-t-il fait à 14h32 ? »).<br>API : `/api/vision/analyze`, `/api/vision/detect`, `/api/vision/summary`, `/api/vision/index`. | `modules/vision_engine.py`, `yolov8n.onnx`, `gemma4:12b`, `/api/vision/*`, RAG visuel |

---

## 🎭 THÈME 5 : CRÉATIVITÉ, APPRENTISSAGE CONTINU & AUTONOMIE ÉNERGÉTIQUE (M18–M20) — *Différenciation*

| # | Milestone | Description Détaillée | Livrables Clés |
|---|-----------|----------------------|----------------|
| **M18** | **Narratif & Mondes Persistants** | `gaia_dreams.py` : détourne infra prod (learning_log + nemotron + rag_judge) pour **générer des rêves** (parole non-utilitaire). Routeur P5 : mots-clés « rêve/songe/intuition » → agent `dream`. Endpoint `/api/dream`. Monde persistant : entités, lieux, relations stockés en RAG + graphe léger (NetworkX). Roleplay multi-agents (PNJ avec prompts contractuels). Qualité rêve notée via `rag_judge` détourné. | `modules/creative.py`, `modules/dreams.py`, `/api/dream`, graphe monde `D:\Gaia\world.graphml` |
| **M19** | **Prompts Contractuels Auto-Améliorants** | **Contrat** = `input_schema` + `template` (Jinja2) + `output_schema` + `validateur` + `modèle_préféré` + `température`. Stockés `D:\Gaia\prompts\contracts/{name}_v{ver}.json`. **Moteur** `PromptContract.execute(vars)` : validation entrée → rendu → appel LLM (`ollama_chat format=json`) → validation sortie → retry 1x si échec. **Optimiseur M19** : analyse métriques `metrics/{name}_v{ver}_metrics.jsonl` (taux succès, latence, score qualité) → si échec >20% ou qualité <0.7 → méta-prompt LLM (qwen2.5:14b) propose nouvelle version → commit Git auto. Registre `registry.yaml` mappe tâche → contrat actif. | `modules/prompt_contract.py`, `modules/prompt_optimizer.py`, `D:\Gaia\prompts\contracts\`, `D:\Gaia\prompts\metrics\`, `registry.yaml` |
| **M20** | **Autonomie Énergétique & Tokens (Budget & Sleep)** | **Budget tokens/cycle** : `MAX_TOKENS_PER_CYCLE` dans `gaia.json`. `agent_loop` tracke `estimated_cost` dans `Plan` → stop si dépassement. **Fenêtre glissante contexte** : 20 derniers items (~8k tokens). Si >15 items → summarisation anciens 10 via qwen2.5:3b → remplacement. **Sommeil/Veille** : cycle circadien configurable (ex: 02h-06h veille). En veille : capture 0.1fps, pas d'inférence lourde, seulement détection mouvement → alerte si anomalie. **Tracking énergie** : `duration_ms × GPU_power_estimate` → log `learning_log` → rapport journalier « coût énergétique par tâche ». Objectif : < 5 kWh/jour mesh complet. | `gaia_common:token_budget`, `agent_loop:context_window`, `modules/circadian.py`, `telemetry:energy_report` |

---

## 📦 RÉSUMÉ PAR THÈME

| Thème | Milestones | Objectif Macro |
|-------|------------|----------------|
| **1. Fondations** | M1–M5 | Socle technique solide, config unique, conventions strictes |
| **2. Modularité & Mesh** | M6–M10 | Architecture distribuée, découverte auto, protocole standard (MCP) |
| **3. Autonomie** | M11–M15 | Boucle O-R-A-V complète, observabilité, continuité, déploiement pro |
| **4. Mesh & Vision** | M16–M17 | 3 nœuds spécialisés, vision lourde sur GPU dédié |
| **5. Créativité & Soutenabilité** | M18–M20 | Différenciation (rêves, narration), auto-amélioration, budget énergie/tokens |

---

## 🔗 DÉPENDANCES CRITIQUES (Chemin Critique)

```mermaid
graph TD
    M1 --> M4
    M2 --> M4
    M3 --> M4
    M4 --> M5
    M5 --> M6
    M6 --> M7
    M5 --> M8
    M8 --> M9
    M8 --> M10
    M10 --> M14
    M7 --> M14
    M3 --> M14
    M14 --> M15
    M8 --> M16
    M10 --> M16
    M1 --> M17
    M16 --> M17
    M14 --> M18
    M3 --> M18
    M14 --> M19
    M5 --> M19
    M14 --> M20
    M11 --> M20
```

**Jalons bloquants** : M5 (normes), M8 (mesh discovery), M10 (MCP), M14 (boucle autonomie).

---

## ✅ DÉFINITION OF DONE (Par Milestone)

- [ ] Code dans `core/` ou `modules/` (pas à la racine sauf entry points)
- [ ] Importe `gaia_common` en premier (via `bootstrap.py`)
- [ ] Respecte `CONVENTIONS.md` (KEYWORDS, `_agent_*`, `_DISPATCH`, `ok/err`)
- [ ] Config via `gaia_common.cfg()` uniquement (pas de dur)
- [ ] Test ad-hoc `hermes-verify-*.py` dans `%TEMP%` → exécuté → nettoyé
- [ ] Docstring + type hints + log `gaia_common.log_event()`
- [ ] Commit message : `feat(mX): description` + push branche correspondante
- [ ] Skill Hermes créé/maj si pattern réutilisable

---

## 🎯 PROCHAINE ACTION IMMÉDIATE

1. **Finaliser skills manquantes** depuis notebook : `gaia-context-management` (M20), `gaia-narrative-creative` (M18)
2. **Intégrer M14** dans `supervisor.py` : `agent_loop.py` + `auto_eval.py` (Juge/Avocat/Évaluateur)
3. **Valider M8/M9** sur Mini-PC réel (clé USB, `gaia-setup.ps1` admin, ping RJ45)
4. **M10 MCP Server** : exposer `rag_search`, `generate_response`, `evaluate_answer` sur Puissance:8001/mcp

---

*Document vivant — mis à jour à chaque milestone. Source de vérité pour l'équipe (toi + moi).*