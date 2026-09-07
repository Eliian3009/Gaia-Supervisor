# 🌳 SKELETTE GA-IA — Structure cible après nettoyage

Dernière mise à jour : septembre 2026
Répertoire racine : `C:\Users\sangoku\Gaia-Supervisor`

Ce fichier définit la structure minimale du dépôt GA-IA.
Tout ce qui n'est pas listé ici est candidat à l'archivage ou à la suppression.

## Structure racine (fichiers et dossiers)

```
Gaia-Supervisor/
├── .cursorrules                          # Règles du projet pour Cursor/Agents
├── .env.gaia-real.example                # Exemple de fichier d'environnement
├── .gitattributes                         # Configuration Git (CRLF/LF)
├── .gitignore                             # Fichiers ignorés par Git
├── gaia.json.example                      # Exemple de configuration Gaia
├── gaia_common.cfg                        # Configuration commune
├── gaia_opal_run.py                       # Lanceur principal Gaia-Opal
├── GaiaLauncher.pyw                       # Lanceur Windows (PyQt)
├── leaf_connect.py                        # Client de connexion minimal
├── LICENSE                                # Licence du projet
├── mediamtx.yml                           # Configuration MédiaMTX (flux vidéo)
├── opencode.json                          # Configuration OpenCode
├── os.py                                  # Boot/Kernel Gaia-OS (point d'entrée)
├── pyproject.toml                         # Configuration Python (dépendances, build)
├── README.md                              # Documentation principale
├── requirements.txt                       # Dépendances Python
├── SECURITY.md                            # Politique de sécurité TRUST=0
├── supervisor.py                          # Superviseur web legacy
├── VERSION_MANIFEST.json                  # Manifeste des versions
│
├── apps/                                  # [PKG] Applications Gaia (32 panneaux)
│   ├── __init__.py
│   ├── base.py
│   ├── registry.py
│   ├── agenda/
│   ├── autopilot/
│   ├── codegraph/
│   ├── connection_hub/
│   ├── contacts/
│   ├── creation_hub/
│   ├── deploy/
│   ├── dreams/
│   ├── files/
│   ├── fleet/
│   ├── gaia_hub/
│   ├── github/
│   ├── health/
│   ├── home/
│   ├── imagegen/
│   ├── knowledge/
│   ├── mail/
│   ├── network/
│   ├── notes/
│   ├── plugins/
│   ├── sense/
│   ├── settings/
│   ├── skills_hub/
│   ├── studio3d/
│   ├── system_panel/
│   ├── terminal/
│   ├── unreal/
│   ├── vision/
│   ├── voice/
│   └── world/
│
├── boot/                                  # [PKG] Boot system
│   ├── __init__.py
│   └── os.py
│
├── bus/                                   # [MOD] Bus NATS — client + tests mesh
│   ├── client.py
│   └── test_mesh.py
│
├── config/                                # Configuration JSON/YAML
│   ├── gaia.json                          # Config principal (placeholder)
│   └── gaia.minipc.json                   # Config mini-PC
│
├── core/                                  # [PKG] Noyau GA-IA
│   ├── __init__.py
│   ├── gaia_common.py                     # 30 Ko — Config, Ollama, helpers
│   ├── gaia_chat.py                       # 28 Ko — Agent conversationnel
│   ├── nl_intents.py                      # 35 Ko — Intentions NL
│   ├── intent_router.py                   # 26 Ko — Routeur d'intentions
│   ├── eval_models.py                     # 20 Ko — Évaluation modèles
│   ├── agents/                            # Agents visuels
│   ├── routers/                           # Routeurs IA
│   └── ...
│
├── data/                                  # Données métiers
│   ├── autopilot/
│   ├── openship/
│   └── worldmonitor/
│
├── deploy/                                # Déploiement 4-device
│   ├── README.md
│   ├── pc-puissance/
│   ├── mini-pc/
│   │   ├── gaia-rust.service              # Service systemd
│   │   ├── deploy.sh                      # Script automatisé
│   │   └── README.md
│   ├── tablette/
│   └── iphone/
│
├── desktop/                               # Application Tauri 2 (Rust + React)
│   ├── src/                               # Code source React/TS
│   ├── src-tauri/                         # Code source Rust
│   └── package.json
│
├── docs/                                  # Documentation (150+ fichiers)
│   ├── README.md
│   ├── AGENTS.md
│   ├── ARCHITECTURE.md
│   ├── ARCHITECTURE-FINALE.md
│   ├── FEUILLE-DE-ROUTE.md
│   ├── ROADMAP-2026.md
│   ├── TRUST-AND-SECURITY.md
│   ├── TESTS.md
│   ├── roadmap/
│   ├── presentation/
│   ├── tuto/
│   └── validation/
│
├── edge/                                  # [MOD] Edge AI
│   ├── edge_llm.py
│   ├── gaia_service.py
│   ├── llm_streamer.py
│   └── node_agent.py
│
├── installer/                             # Installation Windows
│   ├── Build-Installer.ps1
│   ├── Install-Gaia.bat
│   └── ...
│
├── kernel/                                # [PKG] Kernel GA-OS
│   ├── __init__.py
│   └── selftest.py
│
├── logs/                                  # Fichiers de log
│
├── memory/                                # Mémoire persistante
│   ├── creations/
│   ├── dreams/
│   ├── generations/
│   └── personal/
│
├── modules/                               # [PKG] Modules GA-IA
│   ├── __init__.py
│   ├── chat_api.py                        # API de chat (local modifié)
│   ├── chat_pwa.py                        # Chat PWA (local modifié)
│   ├── network_devices.py                 # 27 Ko
│   ├── vision_engine.py                   # 25 Ko
│   ├── unreal_bridge.py                   # 24 Ko
│   └── ...
│
├── registry/                              # Registre des composants
│   ├── __init__.py
│   └── node_registry.py                   # Topologie 2 nœuds TRUST=0
│
├── rust/                                  # Ancien projet Rust (Tauri)
│   └── crates/
│
├── rust_core/                             # 🦀 Serveur Rust (Axum + CLI clap)
│   ├── Cargo.toml                         # clap, axum, tokio, serde, JWT
│   ├── src/
│   │   ├── main.rs                        # Serveur HTTP (9 endpoints)
│   │   ├── cli.rs                         # CLI clap (Args + NodeRole)
│   │   ├── lib.rs                         # Librairie
│   │   ├── mesh/
│   │   │   ├── discovery.rs               # Découverte 4 devices
│   │   │   ├── nats_client.rs             # Client NATS
│   │   │   └── tcp_direct.rs              # RJ45 direct
│   │   ├── vector/
│   │   │   ├── cache.rs                   # Cache LRU
│   │   │   ├── embeddings.rs              # Embeddings
│   │   │   └── qdrant_client.rs           # Client Qdrant
│   │   ├── security/
│   │   │   ├── auth.rs                    # JWT Auth
│   │   │   ├── encryption.rs              # AES-256
│   │   │   ├── middleware.rs              # Auth middleware
│   │   │   └── tls.rs                     # TLS 1.3
│   │   ├── persistence/
│   │   │   ├── foundation_db.rs           # KV Store
│   │   │   ├── transactions.rs            # ACID
│   │   │   └── backup.rs                  # Backup
│   │   ├── network/
│   │   │   ├── ping.rs                    # Ping TCP
│   │   │   ├── tcp.rs                     # TCP
│   │   │   └── udp.rs                     # UDP
│   │   ├── system/
│   │   │   ├── monitor.rs                 # Métriques
│   │   │   ├── health.rs                  # Santé
│   │   │   └── health_monitor.rs          # Health Monitor
│   │   └── ws.rs                          # WebSocket broadcast
│   └── bridge_test.py                     # Tests intégration Python↔Rust
│
├── scripts/                               # [MOD] Scripts divers (60+ fichiers)
│   ├── audit/
│   ├── bench/
│   ├── ci/
│   ├── dev/
│   ├── finetune/
│   ├── launchers/
│   ├── security/
│   └── ...
│
├── skills/                                # Skills Hermes Agent (19 skills)
│   ├── README.md
│   ├── agent-formula/SKILL.md
│   ├── cluster-status/SKILL.md
│   ├── code_review/SKILL.md
│   ├── cyber_audit/SKILL.md
│   ├── gaia-reorg/SKILL.md
│   ├── kill_coding/SKILL.md
│   ├── network_sweep/SKILL.md
│   ├── quality_audit/SKILL.md
│   ├── trust-zero/SKILL.md
│   └── ...
│
├── tests/                                 # Tests (148 tests)
│   ├── conftest.py
│   ├── test_imports.py
│   ├── test_boot_chain.py
│   ├── test_apps_action_matrix.py
│   ├── test_apps_smoke.py
│   ├── gui/
│   ├── integration/
│   ├── mocks/
│   ├── network/
│   ├── performance/
│   ├── security/
│   ├── simulation/
│   └── unit/
│
├── ui/                                    # [PKG] Interface PyQt6 (43 fichiers)
│   ├── __init__.py
│   ├── ambient_paint.py                   # Peinture ambiante (thème)
│   ├── amber_glass.py                     # Rendu verre ambre
│   ├── amber_glass_pill.py                # Boutons pilule
│   ├── card_styles.py                     # Styles cartes
│   ├── center_stage.py                    # Zone centrale
│   ├── command_palette.py                 # Palette de commandes
│   ├── connection_status_bar.py           # Barre de connexion
│   ├── controls.py                        # Boutons, toggles, thèmes
│   ├── compose_canvas.py                  # Canvas composition
│   ├── dpi.py                             # Gestion DPI
│   ├── expert_shell.py                    # Shell expert
│   ├── expert_sidebar.py                  # Sidebar expert
│   ├── frigate_dashboard.py               # Dashboard Frigate
│   ├── gaia_minimal.py                    # Shell minimal
│   ├── global_search.py                   # Recherche globale (Ctrl+K)
│   ├── hardware_gauge.py                  # Jauges hardware
│   ├── health_widget.py                   # Health Monitor UI
│   ├── insight_rail.py                    # Rail insight
│   ├── insight_mount.py                   # Montage insight
│   ├── live_creations.py                  # Créations live
│   ├── media_bar.py                       # Barre média
│   ├── minimal_qss.py                     # QSS minimal
│   ├── monitoring_dashboard.py            # Dashboard monitoring
│   ├── nav_two_tier.py                    # Navigation 2 niveaux
│   ├── novice_home.py                     # Accueil novice
│   ├── pill_metrics.py                    # Métriques pilule
│   ├── shell_chrome.py                    # Chrome shell
│   ├── skin_concept_button.py             # Bouton concept skin
│   ├── skin_icons.py                      # Icônes skin
│   ├── skin_layouts.py                    # Layouts skin
│   ├── skin_selector.py                   # Sélecteur skin
│   ├── status_column.py                   # Colonne statut
│   ├── surface_mode_bar.py                # Barre modes surface
│   ├── surface_views.py                   # Vues surface
│   ├── themes.py                          # 9 thèmes commutables
│   ├── theme.py                           # Tokens unifiés
│   ├── ui_cube.py                         # Cube UI
│   ├── ui_typography.py                   # Typographie
│   └── widgets/
│       └── wasteland_textures.py          # Textures Wasteland
│
└── voice/                                 # [MOD] Services vocaux
    ├── asr_service.py                     # Service ASR (reconnaissance)
    └── tts_service.py                     # Service TTS (synthèse)
```

## Ce qui a été nettoyé (archivé dans `_archive/` ou supprimé)

| Élément supprimé | Raison | Destination |
|-----------------|--------|-------------|
| `embeddings/` | Module orphelin, 0 import | Supprimé |
| `vision/` | Module orphelin, 0 import | Supprimé |
| `tests/` (ancien) | Déplacé vers `tests/` racine | Restructuré |
| `tools/` | Utilitaires CLI orphelins | `_archive/tools/` |
| `legacy/` | Code legacy historique | `_archive/legacy/` |
| `GSKELETTE.md` | Document de squelette (remplacé par ce fichier) | Supprimé |
| `*_backup/` | Backups de travail | `_archive/` si contenu utile |
| `.venv/` | Environnement virtuel | Ne pas committer |
| `rust/target/` | Artéfacts de compilation | Ne pas committer |
| `models/` | Modèles Ollama (données) | Ne pas committer |
| `node_modules/` | Dépendances Node | Ne pas committer |

## Ce qui ne doit JAMAIS être supprimé

- `os.py` — Boot kernel Gaia-OS
- `gaia_opal_run.py` — Lanceur principal
- `GaiaLauncher.pyw` — Lanceur Windows
- `supervisor.py` — Superviseur web
- `core/` — Noyau (120+ fichiers importés)
- `modules/` — Modules (50+ fichiers, dont chat_api.py et chat_pwa.py modifiés localement)
- `ui/` — Interface PyQt6 (43 fichiers)
- `apps/` — Applications (32 panneaux)
- `rust_core/` — Serveur Rust (36 fichiers, 42 tests)
- `boot/` — Boot (3 imports)
- `kernel/` — Kernel (30+ imports)
- `bus/`, `edge/`, `voice/`, `scripts/` — Modules utilisés
- `config/`, `data/`, `desktop/`, `docs/`, `installer/`, `registry/`, `skills/` — Éléments projet
- `tests/` — 148 tests (122 passed, 15 failed, 4 skipped)
- `deploy/` — Déploiement 4-device

## Structure cible après nettoyage (résumé)

**7 packages Python (avec __init__.py) :**
- `apps/`, `boot/`, `core/`, `kernel/`, `modules/`, `ui/`, `tests/`

**4 modules Python (sans __init__.py, mais importés) :**
- `bus/`, `edge/`, `voice/`, `scripts/`

**1 package Rust :**
- `rust_core/` — Serveur HTTP Axum + CLI clap

**7 dossiers de projet (référencés) :**
- `config/`, `data/`, `desktop/`, `docs/`, `installer/`, `registry/`, `skills/`

**1 dossier de déploiement :**
- `deploy/` — 4 devices (pc-puissance, mini-pc, tablette, iphone)

**1 dossier d'archivage :**
- `_archive/` — Données historiques (17 sous-dossiers)

**Éléments conservés en racine :**
- Fichiers de configuration (.cursorrules, .gitattributes, .gitignore, *.cfg, *.json, *.toml, *.yml)
- Fichiers d'entrée (os.py, gaia_opal_run.py, GaiaLauncher.pyw, supervisor.py, leaf_connect.py)
- Documentation (README.md, SECURITY.md, SKELETTE.md)
- Licence (LICENSE)
- Dépendances (requirements.txt, pyproject.toml, opencode.json)
- Manifeste (VERSION_MANIFEST.json)

## Statistiques (septembre 2026)

| Métrique | Valeur |
|----------|--------|
| **Fichiers Python** | 674 |
| **Fichiers Rust** | 29 |
| **Tests Python** | 148 |
| **Tests Rust** | 42 |
| **Total tests** | **190** |
| **Endpoints HTTP** | 9 |
| **Panneaux UI** | 32 |
| **Thèmes UI** | 9 |
| **Devices** | 4 |
| **Commits** | 25+ |
