# ▌GAIA-OS / Gaia-Opal — v1.0_Final

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](requirements.txt)
[![Statut](https://img.shields.io/badge/statut-pré--release-orange.svg)](#-statut-du-dépôt)
[![English](https://img.shields.io/badge/README-English-blue.svg)](README.en.md)

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau PyQt6 — compagnon **Ga-ia**, **offline-first**, **Trust=0**, interface **100 % française**.

> **Version :** `1.0_Final` · **Entrée UI :** `gaia_opal.py`  
> **Dépôt :** [github.com/Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor) *(privé — préparation publication)*  
> **Doc :** [`docs/README.md`](docs/README.md) · **État réel :** [`ETAT-PROJET.md`](ETAT-PROJET.md)

---

## ⏸ Statut du dépôt

| | |
|---|---|
| **Publication publique** | **En attente** — ne pas rendre le dépôt public ni publier de release tant que la validation terrain Windows n'est pas terminée |
| **Branche de référence** | `main` |
| **Cible utilisateur** | Windows 10/11 · Python 3.11 · Ollama local |
| **Développement / CI** | Linux possible avec `GAIA_SIM=1` (UI offscreen, backends simulés) |

Checklist publication : [`docs/PUBLICATION.md`](docs/PUBLICATION.md)

---

## Structure du dépôt (état actuel)## Structure du dépôt (état actuel)

```
Gaia-Supervisor/
├──📦 apps/                     # Applications Gaia (32 panneaux PyQt6)
├──📦 boot/                     # Boot system
├──📦 bus/                      # Bus NATS (client.py, test_mesh.py)
├──📁 config/                   # Configuration JSON/YAML
├──📦 core/                     # Noyau GA-IA (120+ fichiers)
├──📁 data/                     # Données métiers
├──📁 desktop/                  # Tauri 2 + React/TS
│   ├── src/                    # Frontend React/TS
│   └── src-tauri/              # Backend Rust (Cargo.toml, main.rs, tauri.conf.json)
├──📁 docs/                     # Documentation (135+ fichiers .md)
├──📦 edge/                     # Edge AI (4 modules)
├──📁 installer/                # Installation Windows
├──📦 kernel/                   # Kernel GA-OS (30+ fichiers)
├──📁 logs/                     # Logs
├──📁 memory/                   # Mémoire persistante
├──📦 modules/                  # Modules GA-IA (50+ fichiers)
├──📁 registry/                 # Registre
├──📦 scripts/                  # Scripts divers (60+ fichiers)
├──📁 skills/                   # Skills Hermes Agent (19 skills)
├──📦 ui/                       # Interface PyQt6 (40+ fichiers)
├──📦 voice/                    # Services vocaux (ASR/TTS)
│
├──📄 os.py                     # Boot kernel Gaia-OS
├──📄 gaia_opal_run.py          # Lanceur principal Gaia-Opal
├──📄 GaiaLauncher.pyw          # Lanceur Windows (pyw)
├──📄 supervisor.py             # Superviseur web legacy (FastAPI/UVicorn)
├──📄 leaf_connect.py           # Client de connexion minimal
├──📄 VERSION_MANIFEST.json     # Version 1.0_Final
├──📄 gaia_common.cfg           # Configuration commune
├──📄 requirements.txt          # Dépendances Python
├──📄 pyproject.toml            # Configuration Python
├──📄 SKELETTE.md               # Structure détaillée du dépôt
├──📄 README.md                 # Ce fichier
├──📄 SECURITY.md               # Politique sécurité TRUST=0
└──🗄 _archive/                 # Archivé (legacy, tests, outils, modules_transition...)
```

En bref (ce qui existe vraiment)

| Élément | Réalité vérifiée |
|---------|------------------|
| **Applications** | **32 panneaux** enregistrés dans `apps/registry.py` |
| **Mode novice** | Chat Ga-ia plein écran, tiroirs média/savoir, bascule Expert |
| **Mode expert** | Barre de **32 modules** groupés + rail **InsightRail** (modèles, VRAM/RAM/CPU/GPU/NPU) |
| **Agents visibles** | **5 chips** (Ga-ia, Création, Connexion, Quotidien, Paramètres) + routage auto vers 7 domaines backend |
| **Skins UI** | **5 concepts** (`chat-first`, `hub-tuiles`, `rail-contextuel`, …) — sélecteur en mode expert |
| **Thème** | **Orange Rouille** + polish ambre/verre, fond dégradé sombre (`ui/ambient_paint.py`) |
| **Modèle chat défaut** | `qwen3:14b` via Ollama (`ollama pull qwen3:14b`) |
| **Version données** | `gaia_version` dans config + `_gaia_meta` dans JSON persistés (`core/version_meta.py`) |
| **EXE Windows** | `Gaia-Opal-1.0_Final.exe` (build PyInstaller) |

---

## Principes

| Principe | Détail |
|----------|--------|
| **Offline-first** | Modèles et données sous `GAIA_BASE` — aucun cloud obligatoire |
| **Trust=0** | Pas d'action réseau / mail / deploy sans confirmation humaine |
| **Deux modes** | **Novice** (chat) · **Expert** (32 modules + chrome complet) |
| **Robustesse** | Mode SIM si matériel absent (`GAIA_SIM=1`) |
| **Langue** | Interface française |

---

## ▌Gaia-OS Tauri / Rust Desktop (Nouvelle architecture v2)

Une nouvelle architecture de bureau native Tauri v2 + Rust est disponible sous `rust/` et `desktop/`, intégrant le **Copper Console Command Center**, le module **Chat multi-fournisseur** (Ollama local, OpenRouter, cloud compatible) et l'autorité de sécurité stricte **Trust=0**.

### Prérequis
- **Rust** (stable, 1.80+) : `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh`
- **Node.js** (v20+) & **npm** : pour le frontend React/TypeScript
- **Linux** (paquets système webview) :
  ```bash
  sudo apt-get install -y libwebkit2gtk-4.1-dev build-essential curl wget libssl-dev libayatana-appindicator3-dev librsvg2-dev
  ```

### Lancement en développement
```bash
cd desktop
npm install
npm run dev           # Serveur Vite seul (http://localhost:1420)
npx tauri dev         # Application de bureau complète avec backend Rust
```

### Tests automatisés (Rust & Frontend)
```bash
# Tests unitaires et d'intégration Rust (sécurité Trust=0, audit, chat, providers)
cargo test --manifest-path rust/Cargo.toml

# Tests unitaires frontend (Vitest / React Testing Library)
cd desktop && npm test

# Build de production frontend
cd desktop && npm run build

# Build du binaire natif Tauri
cd desktop && npx tauri build --no-bundle
```

---

## Installation (développement)

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
```

| Profil | Commande |
|--------|----------|
| **Windows** | `Install-Gaia.bat` puis `Lancer-GaiaOpal-Avec-Ollama.bat` |
| **Manuel** | `pip install -r requirements.txt` · copier `config/gaia.json.example` → `config/gaia.json` |
| **LLM** | `ollama pull qwen3:14b` · optionnel : `qwen3:8b` (profil rapide) |

`GAIA_BASE` : variable d'environnement > `config/gaia.json` > racine du repo (portable).

Guide : [`installer/README-INSTALLATION.md`](installer/README-INSTALLATION.md) · [`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md) · **Lanceurs :** [`LANCER.md`](LANCER.md)

---

## Interface — captures à jour (2026-08-15)

Captures régénérées en VM Linux (`GAIA_SIM=1`, `QT_QPA_PLATFORM=offscreen`) — **50 PNG** reflétant le polish UI actuel (ambre/verre, fond sombre, InsightRail, 5 skins).

### Refonte UI (2026-08-25) — surfaces 5 types

| Capture | Description |
|---------|-------------|
| ![UI refonte chat](docs/tuto/screenshots/00-refonte-ui-1.0_Final-chat.png) | Vue chat — barre de modes (Chat/Monitor/Operate/Composer), NavTwoTier (Ga-ia/Création/Connexion/Quotidien/Paramètres), rail modèles + hardware monitoring |
| ![UI refonte monitor](docs/tuto/screenshots/01-refonte-ui-monitor.png) | Mode **Monitor** — Health Dashboard (CPU/RAM/Disk/GPU) + Hardware Monitoring (NPU/VRAM/GPU/RAM/CPU) + modèles |
| ![UI refonte operate](docs/tuto/screenshots/01-refonte-ui-operate.png) | Mode **Operate** — grille multi-agents / ops |
| ![UI refonte compose](docs/tuto/screenshots/01-refonte-ui-compose.png) | Mode **Compose** — atelier visuel canvas (glisser-déposer modules) |

### Les 5 skins UI (concepts `core/ui_skin.py`)

> Le layout chrome est unifié « rail-contextuel » par design ; chaque concept se distingue
> par son **accent signature** rendu ici via son thème associé.

| Skin | Accent / thème | Capture |
|------|----------------|---------|
| 💬 Chat d'abord (`chat-first`) | Vert · Gaia Crystal | ![skin chat-first](docs/tuto/screenshots/skin-chat-first.png) |
| ◼ Hubs en tuiles (`hub-tuiles`) | Bleu · Gaia Friendly | ![skin hub-tuiles](docs/tuto/screenshots/skin-hub-tuiles.png) |
| │ Rail contextuel (`rail-contextuel`, défaut) | Ambre · Orange Rouille | ![skin rail-contextuel](docs/tuto/screenshots/skin-rail-contextuel.png) |
| ⋯ Onglets + recherche (`onglets-recherche`) | Violet · Ga-ia Violet | ![skin onglets](docs/tuto/screenshots/skin-onglets-recherche.png) |
| ↓ Flux unique (`flux-unique`) | Teal · Opal Pro | ![skin flux-unique](docs/tuto/screenshots/skin-flux-unique.png) |

### Mode novice

| Capture | Description |
|---------|-------------|
| ![Mode simple](docs/tuto/screenshots/01-fenetre-mode-simple.png) | Fenêtre complète — chat + rail modèles à droite |
| ![Conversation](docs/tuto/screenshots/02-mode-simple-conversation.png) | Bulles utilisateur / agent |
| ![Autopilot](docs/tuto/screenshots/03-mode-simple-autopilot.png) | Toggle Auto activé |
| ![Tiroir média](docs/validation/screenshots/minimal-ui/03-minimal-tiroir-media.png) | Panneau caméra / micro |
| ![Conversation outils](docs/validation/screenshots/minimal-ui/04-minimal-conversation.png) | Chat + contexte |

### Mode expert

| Capture | Description |
|---------|-------------|
| ![Mode expert](docs/tuto/screenshots/04-fenetre-mode-expert.png) | Chrome expert — agents + barre modules + InsightRail |
| ![Réseau](docs/tuto/screenshots/05-mode-expert-reseau.png) | Module Réseau |
| ![Agenda](docs/tuto/screenshots/06-mode-expert-agenda.png) | Module Agenda |

### 5 skins d'interface (mode expert)

| Skin | Capture |
|------|---------|
| Chat d'abord | ![chat-first](docs/validation/screenshots/5-modes/01-chat-first.png) |
| Hubs en tuiles | ![hub-tuiles](docs/validation/screenshots/5-modes/02-hub-tuiles.png) |
| Rail contextuel | ![rail](docs/validation/screenshots/5-modes/03-rail-contextuel.png) |
| Onglets + recherche | ![onglets](docs/validation/screenshots/5-modes/04-onglets-recherche.png) |
| Flux unique | ![flux](docs/validation/screenshots/5-modes/05-flux-unique.png) |

### Galeries

| Ressource | Contenu |
|-----------|---------|
| [Galerie 32 modules](docs/validation/screenshots/index.html) | **34 PNG** — tous les panneaux expert |
| [Interface minimaliste](docs/validation/screenshots/minimal-ui/index.html) | 5 captures mode simple |
| [Screenshots tuto](docs/tuto/screenshots/) | 6 PNG modes novice/expert |

```bash
# Régénérer toutes les captures (50 PNG)
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_tuto_screenshots.py
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_minimal_ui.py
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_5_modes_screenshots.py
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_all_modules_screenshots.py
```

---

## Architecture UI — novice vs expert

**Un seul shell expert** (`GaiaExpertShell`) ; en mode novice le chrome expert est masqué et le panneau `cube` affiche le chat minimaliste. **InsightRail** (modèles + monitoring matériel) reste visible à droite dans les deux modes.

```
NOVICE                          EXPERT
┌──────────────────────────┐    ┌────────────────────────────────────┐
│ Header simplifié         │    │ Header + AgentRail + ModuleChipBar │
│ Chat Ga-ia               │    │ Module courant (lazy-load)         │
│                          │    │ Tiroirs latéraux (état, créations) │
├──────────────────────────┤    ├────────────────────────────────────┤
│ InsightRail (modèles,    │    │ InsightRail (idem)                 │
│ NPU/VRAM/RAM/CPU/GPU)    │    │ + sélecteur skin (5 modes)         │
└──────────────────────────┘    └────────────────────────────────────┘
```

```bat
Lancer-GaiaOpal-Mode-Simple.bat    rem novice
Lancer-GaiaOpal-Mode-Expert.bat    rem expert
```

Agents : [`docs/AGENTS-SPECIALISES.md`](docs/AGENTS-SPECIALISES.md) · Skins : [`docs/presentation/alternatives-unifiees/LIRE.md`](docs/presentation/alternatives-unifiees/LIRE.md)

---

## Validation (2026-08-15)

Tests exécutés sur `main` — **VM Linux**, `GAIA_SIM=1`, `QT_QPA_PLATFORM=offscreen`. Rapport complet : [`DEBUG-FULL.md`](DEBUG-FULL.md).

| Suite | Résultat | Notes |
|-------|----------|-------|
| **Pytest complet** | **644 passed**, 18 failed, 4 skipped | ~7 min 30 · échecs = intégration / infra (Qdrant, OAuth live, torch/CUDA, mesh réel) |
| **Gate publication** | **61 passed**, 1 skipped | UI, skins, apps, boot, version |
| **5 skins** | **5/5 PASS** | `scripts/verify_skin_button_logic.py` |
| **ToolRegistry** | **461 outils** · hash `df7f969bc2701285` | `python3 tools/export_registry.py --check` |
| **Boutons UI** | 63 connectés / 30 panneaux | `ui_audit.py` |
| Captures UI | **50 PNG** | 6 tuto + 5 minimal + 5 skins + 34 modules |

> Les 18 échecs pytest ne bloquent pas la publication UI (cœur + apps + skins validés). Verdict détaillé : [`AUDIT-PUBLICATION.md`](AUDIT-PUBLICATION.md) · état global : [`ETAT-PROJET.md`](ETAT-PROJET.md).

---

## 32 applications

Registre : `apps/registry.py` — liste : [`docs/APPS.md`](docs/APPS.md)

cube · gaia_hub · chat · autopilot · skills · codegraph · deploy · sense · world · fleet · files · knowledge · terminal · agenda · network · mail · studio3d · imagegen · dreams · health · github · vision · voice · home · unreal · connection_hub · notes · contacts · plugins · settings · creation_hub · system

| Module | Capture | Module | Capture |
|--------|---------|--------|---------|
| Chat | ![chat](docs/validation/screenshots/chat.png) | Réseau | ![network](docs/validation/screenshots/network.png) |
| Agenda | ![agenda](docs/validation/screenshots/agenda.png) | Courriel | ![mail](docs/validation/screenshots/mail.png) |
| Images | ![imagegen](docs/validation/screenshots/imagegen.png) | Autopilot | ![autopilot](docs/validation/screenshots/autopilot.png) |
| Hub Ga-ia | ![gaia_hub](docs/validation/screenshots/gaia_hub.png) | Création | ![creation_hub](docs/validation/screenshots/creation_hub.png) |

---

## Trust & sécurité

| Mode | Comportement |
|------|--------------|
| **Trust=0** (défaut) | Pas de mutation silencieuse |
| **confirm_token** | Actions sensibles (mail, réseau forcé) |
| **Autopilot** | File d'objectifs via `agent_loop` — activation explicite |

[`docs/TRUST-AND-SECURITY.md`](docs/TRUST-AND-SECURITY.md) · [`SECURITY.md`](SECURITY.md)

---

## Modules récents (v201→v237)

Fonctionnalités livrées dans le code — **validation terrain variable** (voir [`ETAT-PROJET.md`](ETAT-PROJET.md)) :

| Domaine | Modules clés |
|---------|--------------|
| Mesh / réseau | `network_sweep`, `wifi_force_recovery` |
| Mobile | `sync_agenda`, `mobile_sync`, `notifications`, `oauth_qr`, `backup_mobile` |
| IA | `multi_llm_orchestrator`, `autonomy_suite`, `voice_assistant`, `vision_3d` |
| Sécurité | `security_audit`, `settings_hub`, `product_suite` |

Roadmap détaillée : [`docs/V1000-V1900-CONSOLIDE.md`](docs/V1000-V1900-CONSOLIDE.md)

---

## ToolRegistry

**461 outils** découverts au boot (`kernel/tool.py`, hash `df7f969bc2701285`).

| Document | Contenu |
|----------|---------|
| [`REGISTRE.md`](REGISTRE.md) | Liste par catégorie |
| [`INVENTAIRE-OUTILS.md`](INVENTAIRE-OUTILS.md) | Outils + emplacements fichiers (115 fichiers) |
| [`OUTILS-ET-PIPES.md`](OUTILS-ET-PIPES.md) | Outils, pipes et sens entrée/sortie |

---

## Documentation

| Document | Contenu |
|----------|---------|
| [`docs/README.md`](docs/README.md) | Index documentation |
| [`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md) | Installation |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Architecture |
| [`docs/PUBLICATION.md`](docs/PUBLICATION.md) | Publication GitHub *(en attente)* |
| [`DEBUG-FULL.md`](DEBUG-FULL.md) | Debug systématique (644/18 pytest) |
| [`AUDIT-PUBLICATION.md`](AUDIT-PUBLICATION.md) | Verdict publication (2 équipes) |
| [`BENCHMARK-MODELES.md`](BENCHMARK-MODELES.md) | Benchmark modèles (qualité + débit) |
| [`CHANGELOG.md`](CHANGELOG.md) | Historique versions |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Contribuer |
| [`README.en.md`](README.en.md) | English summary |

### PDF & formation

| PDF | Lien |
|-----|------|
| Ergonomie | [`docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf`](docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) |
| Tuto fonctionnement | [`docs/presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf`](docs/presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) |
| Formation dev | [`docs/formation/index.html`](docs/formation/index.html) |

---

## Arborescence (résumé)

```text
Gaia-Supervisor/
├── gaia_opal.py           # Entrée UI PyQt6
├── core/                  # Config, Ollama, agents, nl_intents
├── kernel/                # Gaia agent, ToolRegistry
├── modules/               # Fonctionnalités (mesh, voix, sécurité…)
├── ui/                    # Shells novice/expert, InsightRail, thèmes
├── apps/                  # 32 panneaux lazy-load
├── config/                # gaia.json.example
├── installer/             # Install-Gaia.bat, MSI Inno Setup
├── docs/                  # Guides, tuto, captures, PDF
└── tests/                 # pytest (GUI + modules)
```

---

## Tests

```bash
export QT_QPA_PLATFORM=offscreen GAIA_SIM=1

# Gate publication (rapide, ~2 min)
python3 tools/export_registry.py --check
python3 scripts/verify_skin_button_logic.py
python3 ui_audit.py
python3 -m pytest \
  tests/test_skin_button_logic.py tests/test_ui_skin.py \
  tests/test_apps_action_matrix.py tests/test_modules_validation.py \
  tests/test_expert_shell.py tests/gui/test_smoke_ui.py \
  tests/test_version.py tests/test_boot_chain.py \
  tests/test_knowledge_ui.py -q
```

Windows : `Lancer-Tests-GUI.bat` · suite complète : `pytest` (~7 min, voir [`DEBUG-FULL.md`](DEBUG-FULL.md)).

---

## Licence

MIT — [`LICENSE`](LICENSE) · Attributions tierces : [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md)

---

*Gaia-Opal v1.0_Final · 32 apps · 461 outils · novice + expert · offline-first · Trust=0 · **pré-release — publication en attente***
