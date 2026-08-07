# Feuille de route — Gaia-OS / Gaia-Opal

*MAJ 2026-08-07 · version dev `v1.2.0-opal` · source de vérité : `ETAT-PROJET.md`*

---

## 1. Vision produit

| Niveau | Nom | Rôle | Entry point |
|--------|-----|------|-------------|
| **Noyau** | **Gaia-OS** | Boot, services, ToolRegistry (~235 outils), cluster RJ45 | `os.py` |
| **Interface** | **Gaia-Opal** | Bureau PyQt6 — 21 apps, 3 colonnes, 100 % FR, Trust=0 | `gaia_opal.py` / `Gaia-Opal-<version>.exe` |
| **Optionnel** | Gaia-Web | API FastAPI + UI `:8001` (dev uniquement) | `supervisor.py` + `GAIA_ALLOW_WEB=1` |
| **Persona** | Ga-ia | Chat, objectifs, compagnon offline | app **Chat** + Autopilot |

---

## 2. Jalons versions

| Version | Objectif | Statut | Livrable clé |
|---------|----------|--------|--------------|
| **v1.0.0-opal** | Fusion + UI native sans web | ✅ **Livré** | 21 apps, MSI, doc `docs/`, benchmark SIM |
| **v1.0.1** | Validation terrain Windows | ⏳ En cours | Tests GUI 21/21, Mini-PC RJ45 réel |
| **v1.1** | Courriel OAuth + nettoyage legacy | ⏳ En cours | Graph complet + stubs legacy |
| **v1.1.1-opal** | Graph courriel complet | 🟡 **DRAFT** | Gate terrain → tag · `RELEASE-V1.1.1-DRAFT.md` |
| **v1.2.0-opal** | **UI friendly · Mode Novice / Expert** | ✅ **Livré** | Chat · ambiances · ergonomie · PDF ergonomie/tuto · [`ROADMAP-UI-NOVICE-EXPERT.md`](docs/ROADMAP-UI-NOVICE-EXPERT.md) |
| **v1.2** | Cluster 3 nœuds opérationnel | 📋 Planifié | Caméra Mini-PC live, failover Ollama |
| **v2.0** | Pipelines LLM avancés | 📋 Squelette | LiteLLM, DSPy, Qdrant (`docs/V2-LLM-PIPELINES.md`) |
| **v2.0** | Backend **LocalAI** (optionnel) | 📋 Planifié | Inférence multi-modale Puissance via LiteLLM (`docs/LOCALAI-BACKEND.md`) |
| **v2.1** | **Mémoire agent** (Task Canvas L0–L3) | 📋 Squelette | `task_canvas.py` · `AGENT-MEMORY-LAYERS.md` |

---

## 3. Feuille de route détaillée (à faire)

| Prio | ID | Tâche | Domaine | Version | Critère de fin |
|------|-----|-------|---------|---------|----------------|
| **P0** | Q1 | Tests GUI Windows complets | Qualité | v1.0.1 | `Lancer-Tests-GUI.bat` → 21/21 panneaux PASS |
| **P0** | Q2 | Benchmark Windows (UI non SKIP) | Qualité | v1.0.1 | `bench_features` → 24/24 PASS (0 SKIP Qt) |
| **P1** | H1 | Validation Wi‑Fi/BT matériel (`netsh`) | Réseau | v1.0.1 | Module Réseau sur PC Windows réel |
| **P1** | H2 | Liaison RJ45 Puissance ↔ Mini-PC | Cluster | v1.0.1 | Ping `10.0.0.1` ↔ `10.0.0.2` stable |
| **P1** | H3 | Ollama sur nœud Puissance | Cluster | v1.0.1 | Mini-PC pointe `ollama_base` vers `10.0.0.1` |
| **P2** | M1 | OAuth Microsoft Graph (courriel) | Courriel | v1.1 | sendMail + boîte + delete ✅ · terrain M365 |
| **P2** | M2 | Suppression legacy | Code | v1.2 | ✅ Stubs `gaia_app`, `gaia_opal_panels`, `main_window` retirés |
| **P2** | U1 | **UI Mode Novice** (Cube chat type ChatGPT) | UX | v1.2.0 | 5 j · fin 13/08 · [`ROADMAP-UI-NOVICE-EXPERT.md`](docs/ROADMAP-UI-NOVICE-EXPERT.md) |
| **P2** | U2 | **Caméra / micro visible** depuis Cube | UX | v1.2.0 | 4 j · fin 19/08 |
| **P2** | U3 | **Mode Expert** sidebar réorganisée | UX | v1.2.0 | 4 j · fin 04/09 · tag **09/09** |
| **P2** | M3 | MSI signé + raccourci bureau | Distrib | v1.1 | Install propre sans `start_gaia.bat` |
| **P3** | L1 | LiteLLM (routage modèles) | LLM | v2.0 | Config `gaia.json` + chat multi-modèle |
| **P3** | L2 | DSPy (prompts structurés) | LLM | v2.0 | Agent skills + pipelines |
| **P3** | L3 | Qdrant (RAG vectoriel) | Mémoire | v2.0 | Index remplace / complète FAISS local |
| **P3** | L4 | **LocalAI** backend optionnel (Puissance) | Inférence | v2.0 | `localai_enabled` · route `multimodal` via LiteLLM · Ollama reste défaut |
| **P3** | L5 | **Datasets HF agent-traces** + export Gaia | Agent / données | v2.0 | Filtres Hermes/Nemotron/real-pi/MCPHunt · `gaia_trace_export` · `AGENT-TRACES-DATASETS.md` |
| **P3** | L6 | **Spaces HF** (agents.md / MCP) | Cloud opt-in | v2.0 | `hf_spaces_tools` · stack 21 apps · `GAIA-OS-SPACES-STACK.md` |
| **P3** | L7 | **Mémoire agent** (Task Canvas + L0–L3) | Agent / mémoire | v2.1 | `task_canvas` · offload refs · Mermaid · `AGENT-MEMORY-LAYERS.md` |
| **P3** | S1 | ESP32 RuView live | Sense | v1.2+ | Au-delà du mode SIM |
| **P3** | S2 | Multi-caméra (M5) | Vision | v1.2+ | Matériel + panneau Vision |

---

## 4. Livré v1.0.0-opal (référence)

| Domaine | Fonctionnalité | Fichiers / preuve |
|---------|----------------|-------------------|
| **UI** | 21 apps, 3 colonnes, thèmes | `apps/registry.py`, `gaia_opal.py`, `ui/status_column.py` |
| **Boot** | Kernel sans web par défaut | `os.py native`, `kernel/boot.py` |
| **Trust=0** | Jetons HMAC, recovery réseau | `core/confirm_tokens.py`, `network_force_recovery.py` |
| **Réseau** | SIM / Windows / Forcer | `apps/network/panel.py`, `modules/network_devices.py` |
| **Courriel** | Brouillons + SMTP chiffré | `apps/mail/panel.py`, `modules/email_client.py` |
| **Agent** | Autopilot + agent_loop | `core/autopilot.py`, `modules/agent_loop.py` |
| **Intégrations** | 10 adapters offline | `docs/INTEGRATIONS.md` |
| **Build** | EXE + MSI + sources | `build_opal.spec`, `installer/gaia_opal.iss` |
| **Qualité** | Boucles review + benchmark | `review_loop.py`, `benchmark_loop.py` — **0 FAIL** SIM |
| **Doc** | Hub `docs/` + tuto v1.2 | `docs/README.md`, `TUTO-FONCTIONNEMENT.md`, PDF ergonomie |
| **i18n** | UI française | Accents BT, chat, network corrigés |

---

## 5. Applications (21) — état

| # | App | Rôle | Mode | Statut |
|---|-----|------|------|--------|
| 1 | Cube | Dashboard navigation | Natif | ✅ |
| 2 | Chat | Ga-ia + tools | Natif | ✅ |
| 3 | Autopilot | Objectifs autonomes | Natif | ✅ |
| 4 | Skills | Hub Agent Skills | Natif | ✅ |
| 5 | Code Graph | Impact code | Natif | ✅ |
| 6 | Deploy | Openship | SIM | ✅ |
| 7 | Sense | RuView présence | SIM | ✅ |
| 8 | World | WorldMonitor | SIM | ✅ |
| 9 | Fleet | Orca multi-goals | SIM | ✅ |
| 10 | Fichiers | RAG + archives | Natif | ✅ |
| 11 | Terminal | ToolRegistry direct | Natif | ✅ |
| 12 | Agenda | Planification | Natif | ✅ |
| 13 | **Réseau** | Wi‑Fi + Bluetooth | SIM / réel | ✅ SIM · ⏳ Windows |
| 14 | **Courriel** | Brouillon + SMTP | Natif | ✅ · OAuth v1.1 |
| 15 | 3D | Génération STL | Natif | ✅ |
| 16 | Rêves | Cycles oniriques | Natif | ✅ |
| 17 | Santé | Diagnostic système | Natif | ✅ |
| 18 | GitHub | Recherche repos | Natif | ✅ |
| 19 | Vision | Caméras + visages | Natif | ⏳ matériel |
| 20 | Voix | STT/TTS local | Natif | ✅ |
| 21 | Maison | Domotique | Natif | ✅ |

---

## 6. Milestones historiques (M1–M11)

| # | Milestone | Description | Statut |
|---|-----------|-------------|--------|
| M1 | Supervision caméra + vision | MJPEG, gemma4 | ✅ |
| M2 | Reconnaissance faciale | `face_engine`, embeddings | ✅ |
| M3 | Voix STT/TTS | Ollama + audio local | ✅ |
| M4 | Agent quotidien + agenda | `daily_agent`, agenda | ✅ |
| M5 | Multi-caméra | Plusieurs flux | ⏳ matériel |
| M6 | **Gaia-Opal** UI `.exe` | 21 apps natives | ✅ **v1.0.0-opal** |
| M7 | Présence proactive | Alertes, ntfy | ✅ |
| M8 | Multi-modalité documents | PDF, images | 📋 |
| M9 | Sécurité défensive | Trust=0, path guard | ✅ |
| M10 | Companion JARVIS | Chat + tools | ✅ |
| M11 | Mémoire RAG par individu | `memory_store` | ✅ |

---

## 7. Cluster matériel

| Nœud | IP | Rôle | Statut |
|------|-----|------|--------|
| **Puissance** | `10.0.0.1` | RTX 4070 Ti, LLM lourds, orchestration | ✅ Config |
| **Mini-PC** | `10.0.0.2` | Tête always-on, caméra, agents légers | ⏳ Validation RJ45 |
| **Écran tactile** | — | UI only (Gaia-Opal) | 📋 |
| **iPhone** | Tailscale | Notifications ntfy | 📋 |

Scripts : `Configure-Puissance.ps1`, `Link-MiniPC.ps1`, `Make-Share.ps1`

**Inférence (cible v2.0)** — Ollama = cœur LLM mesh ; LocalAI = backend optionnel multi-modal sur Puissance uniquement :

| Backend | Nœud | Port (défaut) | Rôle |
|---------|------|---------------|------|
| **Ollama** | Puissance + Mini-PC | `11434` | Chat, agent, embeddings — **défaut** (`ollama_base`) |
| **LocalAI** | Puissance seule | `8081` (hôte) → `8080` (conteneur) | Image, audio, TTS, vLLM — route `multimodal` via LiteLLM |

Voir `docs/LOCALAI-BACKEND.md` · upstream : [mudler/LocalAI](https://github.com/mudler/LocalAI)

**Datasets agent-traces (cible v2.0)** — évaluation SFT + contribution open :

| Dataset | Priorité | Usage |
|---------|----------|-------|
| trace-commons/agent-traces | P1 | Patterns skills · exporter traces Gaia |
| valiere/ISETrace | P1 | SFT tool-use (domaines File-IO, Automation…) |
| lambda/hermes-agent-reasoning-traces | P1 | Tool-call + thinking → agent_loop |
| nvidia/Nemotron-Agentic-v1 | P1 | Multi-tour jugé → Autopilot / auto_eval |
| MaxDevv/real-pi-coding-agent-traces-sessions | P1 | Sessions Pi réelles — échec/récupération |
| open-thoughts/AgentTrove | P2 | SFT shell/code filtré |
| cc-traces subagents | P2 | Fleet / Orca |
| mcphunt-agent-traces | P2 | MCP multi-serveur + Trust=0 |
| instrumental-choices-agent-traces | P2 | Contournement consignes |
| Exgentic/agent-llm-traces-v2 | P2 | OTel + bench SWE |

Filtres : `config/agent_trace_filters.json` · export : `scripts/export_agent_trace.py` · doc : `docs/AGENT-TRACES-DATASETS.md`

**Spaces HF (cible v2.0)** — backends cloud opt-in via `agents.md` / MCP :

| Space | Priorité | App Gaia |
|-------|----------|----------|
| microsoft/VibeVoice-ASR-BitNet | P1 | Voix (STT) |
| baidu/Unlimited-OCR | P1 | Fichiers (OCR) |
| microsoft/TRELLIS.2 | P1 | 3D |
| microsoft/Mage-VL | P1 | Vision |

Pont : `modules/hf_spaces_bridge.py` · filtres : `config/hf_spaces_filters.json` · doc : `docs/HF-SPACES-AGENTS.md`

**Mémoire agent (cible v2.1)** — patterns [TencentDB Agent Memory](https://github.com/TencentCloud/TencentDB-Agent-Memory) en Python natif :

| Couche | Module Gaia |
|--------|-------------|
| Court terme | `task_canvas` (Mermaid + `refs/`) |
| L0–L3 | `memory_store` + `profiles` (M13) |

Flag : `task_canvas_enabled` · doc : `docs/AGENT-MEMORY-LAYERS.md`

---

## 8. Portes qualité (Definition of Done)

| Gate | Commande | Seuil v1.0.1 |
|------|----------|--------------|
| Relecture | `python scripts/review_loop.py` | 17/17 syntaxe · 0 🔴🟠🟡 |
| Benchmark | `Lancer-Benchmark.bat` | 0 FAIL |
| Tests headless | `benchmark_loop` §4 | Tous PASS (SKIP Qt OK sur Linux) |
| Tests GUI | `Lancer-Tests-GUI.bat` | 21 panneaux · **requis Windows** |
| Audit code | `python os.py audit` | Gaialyzer green |
| Tag release | `git tag` | `v1.0.1-opal` après Q1+Q2+H1 |

---

## 9. Commandes rapides

| Action | Windows | Dev / CI |
|--------|---------|----------|
| Lancer Gaia-Opal | `Lancer-GaiaOpal.bat` | `python gaia_opal.py` |
| Benchmark complet | `Lancer-Benchmark.bat` | `python scripts/benchmark_loop.py` |
| Audit réorg agents | `Lancer-Agent-Reorg.bat` | `python scripts/agent_reorg_audit.py` |
| Vérif PC réel | `Lancer-Verify-Real-PC.bat` | `python scripts/verify_real_pc.py` |
| Relecture étendue | `Lancer-Review-SIM.bat` | `python scripts/review_loop.py --extended` |
| Tests GUI | `Lancer-Tests-GUI.bat` | `pytest tests/test_apps_smoke.py` |
| Build EXE | `pyinstaller build_opal.spec` | → `dist/Gaia-Opal-<version>/Gaia-Opal-<version>.exe` |
| MSI | `iscc installer\gaia_opal.iss` | → `Gaia-Opal-Setup.exe` |

---

## 10. Documents liés

| Document | Contenu |
|----------|---------|
| `ETAT-PROJET.md` | Statut live (source de vérité) |
| `docs/ARCHITECTURE.md` | Couches système |
| `docs/APPS.md` | Détail des 21 apps |
| `REVIEW-BOUCLE-latest.md` | Dernière relecture |
| `BENCHMARK-BOUCLE-latest.md` | Dernier benchmark |
| `ROADMAP.md` | Historique M1–M20 (archive) → `docs/archive/ROADMAP.md` |
| `docs/V2-LLM-PIPELINES.md` | LiteLLM · DSPy · Qdrant |
| `docs/LOCALAI-BACKEND.md` | LocalAI comme backend optionnel v2.0 |
| `docs/AGENT-TRACES-DATASETS.md` | Datasets HF + filtres + export trace-commons |
| `docs/HF-SPACES-AGENTS.md` | Spaces HF agents.md / MCP + filtres Gaia |
| `config/agent_trace_filters.json` | Filtres AgentTrove / ISETrace (machine-readable) |
| `config/hf_spaces_filters.json` | Filtres Spaces HF (machine-readable) |
| `docs/AGENT-MEMORY-LAYERS.md` | Task Canvas + pyramide L0–L3 (v2.1) |
| `config/agent_memory_layers.json` | Config couches mémoire agent |
| `docs/AGENT-STACK.md` | Pile agent unique + lots réorg R1–R4 |
| `config/gaia_apps_manifest.json` | Manifest unifié 21 apps (généré) |
| `skills/gaia-reorg/SKILL.md` | Procédure réorg assistée par agents |
| `AGENT-REORG-latest.md` | Dernier audit réorganisation |
| `docs/ROADMAP-UI-NOVICE-EXPERT.md` | **Feuille de route UI friendly · Novice / Expert (v1.2.0 — livré)** |
| `docs/tuto/TUTO-FONCTIONNEMENT.md` | **Tutoriel illustré v1.2** |
| `docs/COMPAGNON-VIVANT.md` | Ambiances compagnon vivant |
| `core/module_ergonomics.py` | Matrice ergonomie 21 modules |
| `docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf` | **PDF comparaison ergonomique** |
| `docs/archive/` | Roadmaps et dumps historiques (R2) |

---

*Gaia-OS v1.0.0-opal → v1.1.1-opal (gates) → **v1.2.0-opal (UI friendly livré)** → v2.0 (LLM+traces+Spaces) → v2.1 (task_canvas L7)*
