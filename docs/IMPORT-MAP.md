# IMPORT-MAP — Cartographie des dépendances Gaia-OS

**Dépôt :** `C:\Users\sangoku\Gaia-Supervisor`  
**Généré le :** février 2026  
**Dernier commit concerné :** `68f1518`

---

## Vue d'ensemble

| Package | Rôle | Statut |
|---------|------|--------|
| `apps/` | Panneaux PyQt6 (30 panneaux inscrits dans registry) | ✅ actif |
| `boot/` | Bootstrap du noyau Gaia-OS | ✅ actif |
| `bus/` | Bus de communication (NATS) | ✅ actif |
| `config/` | Fichiers de configuration JSON | ✅ actif |
| `core/` | Noyau fonctionnel (124 fichiers) | ✅ actif |
| `data/` | Données utilisateur | ✅ actif |
| `desktop/` | Portail Tauri 2 / Rust (partiel) | 🟡 partiel |
| `edge/` | Edge LLM / services distants | ✅ actif |
| `installer/` | Scripts d'installation | 🟡 partiel |
| `kernel/` | Noyau système (boot, cycle de vie) | ✅ actif |
| `logs/` | Journaux d'activité | ✅ actif |
| `memory/` | Mémoire persistante | ✅ actif |
| `models/` | Modèles Ollama (GGUF) | ✅ actif |
| `modules/` | Modules fonctionnels (129 fichiers) | ✅ actif |
| `prompts/` | Templates de prompts | ✅ actif |
| `registry/` | Registres (NodeRegistry, AppRegistry) | ✅ actif |
| `resources/` | Ressources statiques | ✅ actif |
| `scripts/` | Scripts utilitaires | ✅ actif |
| `skills/` | Compétences Hermes | ✅ actif |
| `state/` | État système | ✅ actif |
| `ui/` | Interface utilisateur (41 fichiers) | ✅ actif |
| `voice/` | Services vocaux (ASR/TTS) | ✅ actif |
| `voix/` | Dossier orphelin (à nettoyer) | 🔴 orphelin |

---

## Détails par package

### `apps/` — Panneaux PyQt6
- 64 fichiers `.py` dans le package actif
- Registry : `apps/registry.py` avec 32 entrées `AppSpec`
- 2 modes : `novice` / `expert` (`ui/ui_mode.py`)
- Point d'entrée : `gaia_opal_run.py` → `os.py` → `apps/base.py` (BaseAppShell)

### `core/` — Noyau fonctionnel
- 124 fichiers `.py`
- Fichiers clés : `gaia_common.py` (30 Ko), `gaia_chat.py` (28 Ko), `nl_intents.py` (35 Ko), `intent_router.py` (26 Ko), `eval_models.py` (20 Ko)
- Sous-modules : `core/agents/`, `core/config/`, `core/routes/`, `core/ui/`

### `modules/` — Modules fonctionnels
- 129 fichiers `.py`
- Fichiers clés : `github.py` (30 Ko), `network_devices.py` (27 Ko), `vision_engine.py` (25 Ko), `unreal_bridge.py` (24 Ko), `gaia_3d.py` (23 Ko)
- Sous-modules : `modules/agents/`, `modules/chat/`, `modules/devices/`, `modules/vision/`, `modules/voice/`

### `edge/` — Edge LLM
- 5 fichiers `.py`
- Clés : `edge_llm.py`, `gaia_service.py`, `llm_streamer.py`, `node_agent.py`, `__init__.py`
- Connecté à Ollama local (localhost:11434)

### `voice/` — Services vocaux
- 3 fichiers `.py`
- `asr_service.py` (reconnaissance vocale), `tts_service.py` (synthèse vocale), `__init__.py`

### `bus/` — Bus de communication
- 3 fichiers `.py`
- `client.py` (GaiaBus / NATS), `test_mesh.py`, `__init__.py`

### `registry/` — Registres
- `node_registry.py` (topologie 2 nœuds, TRUST=0)
- `app_registry.py` (registry des panneaux UI)

---

## TOPOLOGIE RÉSEAUX (NodeRegistry)

```
┌─────────────────────────────────────────────────────────┐
│  Node A — PC Puissance                                  │
│  IP : 10.0.0.1                                          │
│  CPU : Intel Ultra II 265K                              │
│  GPU : RTX 4070 Ti 12Go Vram                           │
│  RAM : 32 Go DDR5                                       │
│  Rôle : compute, inference, storage                     │
│  Services : Ollama, Edge LLM, NATS bus, storage         │
└─────────────────────────────────────────────────────────┘
                          │
                          │ RJ45 direct
                          ▼
┌─────────────────────────────────────────────────────────┐
│  Node B — Mini PC                                       │
│  IP : 10.0.0.2                                          │
│  CPU : Ryzen 9                                           │
│  Rôle : compute, inference                              │
│  Services : Ollama, Edge LLM, NATS bus                  │
└─────────────────────────────────────────────────────────┘
```

**TRUST=0 :** pas de découverte automatique, pas de trust implicite.  
**Connexion :** RJ45 direct entre les deux machines.  
**Protocole :** NATS via `leaf_connect.py`.

---

## POINTS D'ENTRÉE PRINCIPAL

| Point d'entrée | Rôle |
|----------------|------|
| `os.py` | Noyau de boot (boot Gaia-OS) |
| `gaia_opal_run.py` | Lanceur principal (PyInstaller entry point) |
| `GaiaLauncher.pyw` | Lanceur Windows (.pyw) |

---

## BUILD & DISTRIBUTION

- **PyInstaller version :** 6.21
- **Fichier spec :** `build_opal.spec` (128 lignes)
- **EXE :** `dist/Gaia-Opal-v1.0_Final.exe` (~96,2 Mo)
- **Mode :** windowed (GUI)
- **Test lancé :** timeout 10s, boot OK, GUI active
- **Commit build :** `b5c1fc8`

---

## MODÈLES OLLAMA

| Modèle | Taille | Chemin |
|--------|--------|--------|
| Qwen2.5-7B | ~4 Go | `models/` |
| Qwen3.8-27B | ~9.3 Go (Q4_K_M) | `models/` |
| ... (4 autres) | ~11 Go total | `models/` |

**Endpoint :** `http://localhost:11434`

---

## CONFIGURATION

- **Fichier principal :** `config/gaia.json` (84 chars — contient `ollama_base`, `chat_model`, `base_models`)
- **Manifest apps :** `config/gaia_apps_manifest.json`
- **Version :** `VERSION_MANIFEST.json` (1.0_Final, 696 chars)

---

## SÉCURITÉ TRUSTR=0

- MQTT désactivé par défaut
- Aucun secret en clair
- Tablet / iPhone / Omarchy : pas de nœuds canoniques
- Topologie exacte : 2 nœuds (PC Puissance + Mini PC)
- Leaf connect NATS : authentifié, contrôlé

---

## BRANCHES ACTIVES

| Branche | Commit | État |
|---------|--------|------|
| `main` | `68f1518` | ✅ Synchronisé — MEGA PLAN Phase 3-5 |
| `audit/general-fixes` | `611020a` | 6 commits ahead — build UI |
| `feat/gaia-bus` | `386fb56` | 6 ahead / 40 behind — leaf_connect NATS |
| `fix/devices-p1-20260904` | `4efe9a9` | 6 behind — P1 corrigé |

---

## NOEUDS DU DÉPÔT

| Dossier | Taille | Contenu |
|--------|--------|---------|
| `models/` | ~24 Go | 6 modèles GGUF |
| `dist/` | ~96 Mo | EXE Gaia-Opal-v1.0_Final.exe |
| `_archive/` | ~? Go | 17 sous-dossiers, 763 fichiers archivés |
| `.venv/` | ~? Mo | Python 3.11 venv (PyQt6, PyInstaller, nats-py) |

---

*Document généré par MEGA PLAN — Gaia-Opal v1.0_Final — février 2026*
