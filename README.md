# ▌GAIA-OS / Gaia-Opal — v1.0_Final

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](requirements.txt)
[![Rust](https://img.shields.io/badge/rust-1.80+-orange.svg)](rust_core/Cargo.toml)
[![Statut](https://img.shields.io/badge/statut-pré--release-orange.svg)](#-statut-du-dépôt)

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau PyQt6 — compagnon **Ga-ia**, **offline-first**, **Trust=0**, interface **100 % française**. Le **Rust Core** est le serveur HTTP haute performance (Axum + CLI clap).

> **Version :** `1.0_Final` · **Entrée UI :** `gaia_opal.py`  
> **Dépôt :** [github.com/Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor) *(privé — préparation publication)*  
> **Doc :** [`docs/README.md`](docs/README.md) · **État réel :** [`ETAT-PROJET.md`](ETAT-PROJET.md)

---

## ⏸ Statut du dépôt

| | |
|---|---|
| **Publication publique** | **En attente** — ne pas rendre le dépôt public tant que la validation terrain Windows n'est pas terminée |
| **Branche de référence** | `main` |
| **Cible utilisateur** | Windows 10/11 · Python 3.11 · Ollama local · Rust 1.80+ |
| **Tests** | **190 tests** (152 Python + 38 Rust) |
| **TODO** | **0** |

---

## 🗺️ Architecture 4-Device

| Device | OS | Rôle | IP |
|--------|-----|------|-----|
| **PC-Puissance** | Windows 11 | Compute + Interface | `10.0.0.1` |
| **Mini-PC** | Omarchy | IA Centrale (Gaia-OS + Qdrant + RAG) | `10.0.0.2` |
| **Tablette** | Omarchy | Calendrier / Météo / Nouvelles | `10.0.0.10` |
| **iPhone** | iOS 26 | Accès distant IA | `10.0.0.11` |

```
┌──────────────────────────────────────────────────────────────────────┐
│                          RÉSEAU LOCAL 10.0.0.0/24                    │
│                                                                      │
│   ┌─────────────────┐     RJ45      ┌─────────────────┐             │
│   │  PC-Puissance   │◄─────────────►│    Mini-PC      │             │
│   │  10.0.0.1       │    direct     │    10.0.0.2     │             │
│   │  Windows 11     │               │    Omarchy      │             │
│   │  PyQt6 + Rust   │               │    Full Gaia-OS │             │
│   └───────┬─────────┘               └─────────────────┘             │
│           │                                                          │
│           │ WiFi                                                     │
│   ┌───────┴─────────┐               ┌─────────────────┐             │
│   │    Tablette     │               │     iPhone      │             │
│   │    10.0.0.10    │               │    10.0.0.11    │             │
│   │    Omarchy      │               │    iOS 26       │             │
│   └─────────────────┘               └─────────────────┘             │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 🦀 Rust Core

Serveur HTTP haute performance avec **CLI clap**.

### Commandes CLI

```bash
# Démarrage basique (port 8080, rôle compute)
gaia-rust-core

# Mini-PC (rôle rag)
gaia-rust-core --port 8000 --role rag

# Avec config et logs debug
gaia-rust-core --port 8080 --role compute --config gaia.json --log-level debug

# Mode systemd (non-interactif)
gaia-rust-core --no-interactive --port 8080

# Afficher la config
gaia-rust-core --show-config --port 9090 --role rag

# Help
gaia-rust-core --help
gaia-rust-core --version
```

### Arguments CLI

| Argument | Court | Long | Défaut | Description |
|----------|-------|------|--------|-------------|
| Port | `-p` | `--port` | `8080` | Port d'écoute HTTP |
| Host | `-H` | `--host` | `0.0.0.0` | Adresse d'écoute |
| Config | `-c` | `--config` | — | Fichier de configuration |
| Rôle | `-r` | `--role` | `compute` | `compute`, `rag`, `display`, `mobile` |
| Log level | `-l` | `--log-level` | `info` | `error`, `warn`, `info`, `debug`, `trace` |
| — | — | `--no-interactive` | — | Mode systemd |
| — | — | `--show-config` | — | Affiche la config et quitte |

### Endpoints HTTP

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/health` | GET | Santé du service |
| `/mesh/devices` | GET | Liste des 4 devices |
| `/mesh/ping` | POST | Ping TCP |
| `/vector/search` | POST | Recherche RAG |
| `/vector/index` | POST | Indexation |
| `/security/token` | POST | JWT Auth |
| `/persistence/get` | GET | Lecture KV |
| `/persistence/set` | POST | Écriture KV |

### Tests Rust

```
running 38 tests
test mesh::discovery::tests::test_discovery_new ... ok
test security::auth::tests::test_generate_and_verify_token ... ok
test persistence::foundation_db::tests::test_db_set_and_get ... ok
test vector::cache::tests::test_cache_put_and_get ... ok
test cli::tests::test_args_default ... ok
...
test result: ok. 38 passed; 0 failed
```

### Build

```bash
# Debug
cargo build

# Release (optimisé)
cargo build --release

# Cross-compilation Linux (pour mini-PC Omarchy)
cargo build --release --target x86_64-unknown-linux-gnu

# Tests
cargo test
```

### Structure Rust

```
rust_core/
├── Cargo.toml                 # clap, axum, tokio, serde, JWT
├── src/
│   ├── main.rs                # Serveur HTTP Axum (8 endpoints)
│   ├── cli.rs                 # CLI clap (Args + NodeRole)
│   ├── lib.rs                 # Librairie
│   ├── mesh/
│   │   ├── discovery.rs       # Découverte 4 devices
│   │   ├── nats_client.rs     # Client NATS
│   │   └── tcp_direct.rs      # RJ45 direct
│   ├── vector/
│   │   ├── cache.rs           # Cache LRU
│   │   ├── embeddings.rs      # Embeddings
│   │   └── qdrant_client.rs   # Client Qdrant
│   ├── security/
│   │   ├── auth.rs            # JWT Auth
│   │   ├── encryption.rs      # AES-256
│   │   └── tls.rs             # TLS 1.3
│   ├── persistence/
│   │   ├── foundation_db.rs   # KV Store
│   │   ├── transactions.rs    # ACID
│   │   └── backup.rs          # Backup
│   ├── network/
│   │   ├── ping.rs            # Ping TCP
│   │   ├── tcp.rs             # TCP
│   │   └── udp.rs             # UDP
│   └── system/
│       ├── monitor.rs         # Métriques
│       └── health.rs          # Santé
└── bridge_test.py             # Tests intégration Python↔Rust
```

---

## 📊 Résumé des accomplissements

| Phase | Statut | Livrable |
|-------|--------|----------|
| **P0-P5** Stabilisation → Docs | ✅ 100% | Nettoyage, UI, EXE 96 Mo |
| **P6** Architecture V3 | ✅ 100% | 4 devices, IP fixes, RJ45/WiFi |
| **P7** Déploiement | ✅ 100% | Préconfigs pc/mini-pc/tablette/iphone |
| **P8** Tests | ✅ 100% | 152 tests Python + 38 Rust |
| **P9** Rust Phase 1 | ✅ 100% | Squelette Axum + Mesh + Vector |
| **P10** Rust Phase 2 | ✅ 100% | Compilation + Serveur en ligne |
| **P11** Tests unitaires Rust | ✅ 100% | 38 tests passent |
| **P12** Bridge Python↔Rust | ✅ 100% | 0.39ms/req |
| **P13** UI corrections | ✅ 100% | 5 incoherences corrigées |
| **P14** CLI clap | ✅ 100% | clap 4 + 6 tests + rôles |
| **P15** Déploiement mini-PC | 🟡 Prêt | Binaire 5 Mo + systemd + scripts |
| **P16** Refactor UI 2026 | ✅ 100% | 19 fichiers extraits, -4% lignes |
| **P17** Tests navigation | ✅ 100% | 44 tests, 100% couverture routage |

---

## Structure du dépôt

```
Gaia-Supervisor/
├──📦 apps/                     # 32 panneaux PyQt6
├──📦 core/                     # Noyau GA-IA (120+ fichiers)
├──📦 ui/                       # Interface PyQt6 (65+ fichiers)
│   ├── novice_home.py          # Mode simple (chat) — 280L
│   ├── expert_shell.py         # Mode expert (32 modules) — 307L
│   ├── nav_two_tier.py         # Navigation 2 niveaux
│   ├── status_column.py        # Colonne état live — 425L
│   ├── insight_rail.py         # Rail modèles + hardware — 301L
│   ├── media_bar.py            # Caméra + micro — 213L
│   ├── live_creations.py       # Feed créations — 262L
│   ├── themes.py               # 9 thèmes commutables — 8L
│   ├── card_styles.py          # Styles cartes — 120L
│   ├── theme.py                # Tokens unifiés — 220L
│   ├── controls.py             # Boutons, toggles — 120L
│   ├── metric_row.py           # Barre de charge — 50L
│   ├── model_status_row.py     # Ligne modèle — 50L
│   ├── mode_switch.py          # Interrupteur Simple ↔ Expert — 182L
│   ├── toggle_switch.py        # Interrupteur on/off — 90L
│   ├── chat_bubble.py          # Bulle chat novice — 70L
│   ├── minimal_bubble.py       # Bulle chat minimaliste — 60L
│   ├── nav_module_button.py    # Entrée module — 30L
│   ├── nav_quick_button.py     # Pastille accès rapide — 35L
│   ├── nav_group_card.py       # Groupe repliable — 80L
│   ├── camera_preview.py       # Aperçu caméra OpenCV — 100L
│   ├── mic_level_widget.py     # Indicateur micro — 60L
│   ├── frigate_api.py          # Thread API Frigate — 120L
│   ├── heatmap_widget.py       # Heatmap détecteurs — 80L
│   ├── last_detection_badge.py # Badge dernière détection — 60L
│   ├── minimal_qss_shell.py    # QSS minimaliste shell — 120L
│   ├── minimal_qss_global.py   # QSS minimaliste global — 60L
│   ├── accessibility_qss.py    # Accessibilité (zoom, focus) — 50L
│   ├── creation_viewer.py      # Visionneuse créations — 70L
│   ├── color_constants.py      # Constantes de couleur — 30L
│   ├── wasteland_config.py     # Configuration textures — 15L
│   ├── card_qss.py             # QSS des cartes — 200L
│   ├── theme_definitions.py    # Définitions des 8 thèmes — 308L
│   ├── theme_engine.py         # Moteur de thèmes — 260L
│   ├── status_collectors.py    # Collecteurs métriques — 255L
│   ├── status_card_widget.py   # Widget carte repliable — 100L
│   ├── novice_header.py        # En-tête mode novice — 50L
│   ├── novice_chat_column.py   # Colonne chat novice — 120L
│   └── expert_navigation.py    # Navigation expert — 30L
├──📦 modules/                  # Modules GA-IA (50+ fichiers)
├──📦 rust_core/                # 🦀 Serveur Rust (30 fichiers)
│   ├── Cargo.toml              # clap, axum, tokio, JWT
│   └── src/
│       ├── main.rs             # Serveur HTTP Axum
│       ├── cli.rs              # CLI clap
│       ├── mesh/               # NATS, TCP, Discovery
│       ├── vector/             # Qdrant, Cache LRU
│       ├── security/           # JWT, AES-256, TLS
│       ├── persistence/        # Foundation DB
│       ├── network/            # Ping, TCP, UDP
│       └── system/             # Monitor, Health
├──📦 deploy/
│   └── mini-pc/
│       ├── gaia-rust.service   # Service systemd
│       ├── deploy.sh           # Script automatisé
│       └── README.md           # Prérequis/dépannage
├──📁 docs/                     # Documentation (150+ fichiers)
│   ├── roadmap/
│   │   ├── ROADMAP-2026.md     # Plan de match Phase A→E
│   │   ├── FEUILLE-DE-ROUTE.md # Bilan 5 phases
│   │   ├── ROADMAP-2026.html   # Roadmap visuelle
│   │   └── AVANT-APRES-2026.html # Comparaison avant/après
│   └── TESTS.md                # Stratégie tests
├──📁 _archive/                 # Archivage (legacy, tests, outils)
├──📄 gaia_opal.py              # Entrée UI PyQt6
├──📄 gaia_opal_run.py          # Lanceur principal
├──📄 requirements.txt          # Dépendances Python
├──📄 pyproject.toml            # Configuration Python
├──📄 VERSION_MANIFEST.json     # Version 1.0_Final
└──📄 SECURITY.md               # Politique sécurité TRUST=0
```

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

## Installation (développement)

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
```

### Python

| Profil | Commande |
|--------|----------|
| **Windows** | `Install-Gaia.bat` puis `Lancer-GaiaOpal-Avec-Ollama.bat` |
| **Manuel** | `pip install -r requirements.txt` · copier `config/gaia.json.example` → `config/gaia.json` |
| **LLM** | `ollama pull qwen3:14b` · optionnel : `qwen3:8b` (profil rapide) |

### Rust

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
cd rust_core
cargo build --release
cargo run -- --port 8080 --role compute
```

---

## ▌Gaia-OS Tauri / Rust Desktop (Nouvelle architecture v2)

Une architecture Tauri v2 + React/TS est disponible sous `desktop/`.

```bash
cd desktop
npm install
npm run dev           # Serveur Vite (http://localhost:1420)
npx tauri dev         # Application complète avec backend Rust
npx tauri build       # Build production
```

---

## Tests

### Python (152 tests)

```bash
export QT_QPA_PLATFORM=offscreen GAIA_SIM=1
python3 -m pytest tests/ -q
```

### Rust (38 tests)

```bash
cd rust_core
cargo test
```

### Bridge Python↔Rust

```bash
cd rust_core
python3 bridge_test.py
```

### Nouveaux tests (2026-09-08)

| Fichier | Tests | Description |
|---------|-------|-------------|
| `tests/test_navigation.py` | 8 | Routage NavTwoTier → panel_index |
| `tests/test_error_handling.py` | 20 | Robustesse collecteurs métriques |
| `tests/test_performance.py` | 6 | Switch panel < 100ms |
| `tests/test_critical_files.py` | 5 | Robustesse fichiers critiques |
| `tests/test_integration.py` | 5 | Cohérence globale |
| **Total** | **44** | **100% couverture routage** |

---

## Validation (2026-09-08)

| Suite | Résultat |
|-------|----------|
| **Tests Python** | **152 tests** (148 passed, 4 skipped) |
| **Tests Rust** | **38 tests passent** |
| **Bridge Python↔Rust** | **0.39ms/req** |
| **CLI clap** | **6 tests passent** |
| **Total** | **190 tests** |
| **Binaire Rust** | **5 Mo** (Linux x86_64) |
| **Endpoints Rust** | **8 endpoints fonctionnels** |
| **TODO restants** | **0** |

---

## Refactor 2026-09-08

| Fichier | Avant | Après | Réduction |
|---------|-------|-------|-----------|
| `ui/themes.py` | 476L | 8L | **-98%** |
| `ui/card_styles.py` | 545L | 120L | **-78%** |
| `ui/controls.py` | 411L | 120L | **-71%** |
| `ui/frigate_dashboard.py` | 328L | 120L | **-63%** |
| `ui/status_column.py` | 845L | 425L | **-50%** |
| `ui/insight_rail.py` | 554L | 300L | **-46%** |
| `ui/novice_home.py` | 353L | 280L | **-21%** |

### 19 nouveaux fichiers UI

`metric_row.py`, `model_status_row.py`, `hardware_metrics.py`, `mode_switch.py`, `toggle_switch.py`, `chat_bubble.py`, `minimal_bubble.py`, `nav_module_button.py`, `nav_quick_button.py`, `nav_group_card.py`, `camera_preview.py`, `mic_level_widget.py`, `frigate_api.py`, `heatmap_widget.py`, `last_detection_badge.py`, `minimal_qss_shell.py`, `minimal_qss_global.py`, `accessibility_qss.py`, `creation_viewer.py`, `color_constants.py`, `wasteland_config.py`, `card_qss.py`, `theme_definitions.py`, `theme_engine.py`, `status_collectors.py`, `status_card_widget.py`, `novice_header.py`, `novice_chat_column.py`, `expert_navigation.py`

### 17 commits pushés

Tous les commits sont sur GitHub avec des messages descriptifs.

---

## Licence

MIT — [`LICENSE`](LICENSE) · Attributions tierces : [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md)

---

*Gaia-Opal v1.0_Final · 32 apps · 190 tests · novice + expert · offline-first · Trust=0 · Rust Core + CLI clap · 0 TODO · **pré-release — publication en attente***
