# 🌳 SKELETTE GA-IA — Structure cible après nettoyage

Dernière mise à jour : février 2026
Répertoire racine : C:\Users\sangoku\Gaia-Supervisor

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
│   ├── compute/                           # Panneau Compute/Profil
│   ├── device_manager/                    # Panneau Device Manager
│   ├── ... (autres panneaux)
│   └── ...
│
├── boot/                                  # [PKG] Boot system
│   ├── __init__.py
│   └── ...
│
├── bus/                                   # [MOD] Bus NATS — client + tests mesh
│   ├── client.py
│   └── test_mesh.py
│
├── config/                                # Configuration JSON/YAML
│   ├── gaia.json                          # Config principal (placeholder)
│   └── ...
│
├── core/                                  # [PKG] Noyau GA-IA
│   ├── __init__.py
│   ├── automation_rules.py
│   ├── auto_diag.py
│   ├── config.py
│   ├── ...
│   ├── routers/                           # Routeurs IA
│   └── ...
│
├── data/                                  # Données métiers
│   ├── personae/                          # Personae utilisateurs
│   └── ...
│
├── desktop/                               # Application Tauri 2 (Rust + React)
│   ├── src/                               # Code source React/TS
│   ├── src-tauri/                         # Code source Rust
│   ├── package.json
│   └── ...
│
├── docs/                                  # Documentation (500+ fichiers)
│   ├── README.md
│   ├── AGENTS.md
│   ├── EQUIPE-AGENTS.md
│   ├── V1900-FINAL.md
│   ├── FEUILLE-DE-ROUTE.md
│   ├── TRUST-AND-SECURITY.md
│   ├── ...
│   ├── archive/                           # Archives de documentation
│   ├── presentation/                      # Présentations
│   ├── roadmap/                           # Feuilles de route
│   ├── superpowers/                       # Plans et specs techniques
│   └── tuto/                              # Tutoriels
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
│   ├── Setup-Gaia.ps1
│   ├── config/
│   ├── usb/
│   └── ...
│
├── kernel/                                # [PKG] Kernel GA-OS
│   ├── __init__.py
│   └── ...
│
├── legacy/                                # [ARCHIVÉ] Code legacy (à archiver)
│   ├── archived/                          # Anciennes versions archivées
│   └── review-tools/                      # Outils de review archivés
│
├── logs/                                  # Fichiers de log
│   └── ...
│
├── memory/                                # Mémoire persistante (JSON/notes)
│   └── ...
│
├── modules/                               # [PKG] Modules GA-IA (102+ imports)
│   ├── __init__.py
│   ├── chat_api.py                        # API de chat (local modifié)
│   ├── chat_pwa.py                        # Chat PWA (local modifié)
│   └── ...
│
├── registry/                              # Registre des composants
│   ├── gaia_context.md                    # Documentation du contexte
│   └── ...
│
├── scripts/                               # [MOD] Scripts divers (52 fichiers)
│   ├── agent_reorg_audit.py
│   ├── build_*.py                         # Scripts de build de documentation
│   ├── capture_*.py                       # Scripts de capture
│   ├── export_*.py                        # Scripts d'export
│   ├── make_*.py                          # Scripts de fabrication
│   ├── phase_*.py                         # Scripts de phases
│   ├── presentation_*.py                  # Scripts de présentation
│   ├── render_*.py                        # Scripts de rendu
│   ├── report_*.py                        # Scripts de rapport
│   ├── review_*.py                        # Scripts de review
│   ├── sign_gaia_exe.py                   # Signature de l'EXE
│   ├── skin_*.py                          # Scripts de skin
│   ├── tuto_*.py                          # Scripts de tutoriel
│   ├── verify_*.py                        # Scripts de vérification
│   └── ...
│
├── skills/                                # Skills Hermes Agent
│   ├── README.md
│   ├── agent-formula/SKILL.md
│   ├── cluster-status/SKILL.md
│   ├── code-review-graph/SKILL.md
│   ├── code_review/SKILL.md
│   ├── cyber_audit/SKILL.md
│   ├── engineering/                       # Skills d'ingénierie
│   ├── gaia-reorg/SKILL.md
│   ├── i-have-adhd/SKILL.md
│   ├── kill_coding/SKILL.md
│   ├── loop_engineering/SKILL.md
│   ├── network_sweep/SKILL.md
│   ├── omniroute-local/SKILL.md
│   ├── openship-deploy/SKILL.md
│   ├── orca-fleet/SKILL.md
│   ├── pi-harness/SKILL.md
│   ├── quality_audit/SKILL.md
│   ├── rag-query/SKILL.md
│   ├── runbook_rag/SKILL.md
│   ├── ruview-sense/SKILL.md
│   ├── trust-zero/SKILL.md
│   ├── unreal-hermes/SKILL.md
│   ├── wifi-force/SKILL.md
│   └── worldmonitor/SKILL.md
│
├── tests/                                 # [ARCHIVÉ] Tests (152 fichiers)
│   ├── conftest.py                        # Configuration pytest
│   ├── run_b1.py                          # Lanceur B1
│   ├── smoke_test.py                      # Smoke test
│   ├── benchmark.py                       # Benchmark
│   ├── run_tests.ps1                      # Lanceur Windows
│   ├── run_tests.sh                       # Lanceur Unix
│   ├── test_*.py                          # 147+ tests individuels
│   └── unit_tests.py                      # Tests unitaires regroupés
│
├── tools/                                 # [ARCHIVÉ] Utilitaires CLI (5 fichiers)
│   ├── deploy_exe.py                      # Déploiement EXE
│   ├── export_registry.py                 # Export du registre
│   ├── make_gaia_icon.py                  # Création icône
│   ├── ui_audit.py                        # Audit UI
│   └── verify_opal.py                    # Vérification Gaia-Opal
│
├── ui/                                    # [PKG] Interface PyQt6 (67+ imports)
│   ├── __init__.py
│   ├── ambient_paint.py                   # Peinture ambiante (thème)
│   ├── ...
│   └── ...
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
| `tests/` | Pas d'import mais utilisé par pytest | `_archive/tests/` |
| `tools/` | Utilitaires CLI orphelins | `_archive/tools/` |
| `legacy/` | Code legacy historique | `_archive/legacy/` |
| `GSKELETTE.md` | Document de squelette (remplacé par ce fichier) | Supprimé (ce fichier est le nouveau squelette) |
| `*_backup/` | Backups de travail | `_archive/` si contenu utile |
| `.venv/` (si présent) | Environnement virtuel | Ne pas committer |
| `rust/target/` | Artéfacts de compilation | Ne pas committer |
| `models/` | Modèles Ollama (données) | Ne pas committer |
| `node_modules/` | Dépendances Node | Ne pas committer |
| `desktop/node_modules/` | Dépendances Node du desktop | Ne pas committer |

## Ce qui ne doit JAMAIS être supprimé

- `os.py` — Boot kernel Gaia-OS
- `gaia_opal_run.py` — Lanceur principal
- `GaiaLauncher.pyw` — Lanceur Windows
- `supervisor.py` — Superviseur web
- `core/` — Noyau (255+ fichiers importés)
- `modules/` — Modules (102+ imports, dont chat_api.py et chat_pwa.py modifiés localement)
- `ui/` — Interface PyQt6 (67+ imports)
- `apps/` — Applications (80+ imports)
- `boot/` — Boot (3 imports)
- `kernel/` — Kernel (67+ imports)
- `bus/`, `edge/`, `voice/`, `scripts/` — Modules utilisés
- `config/`, `data/`, `desktop/`, `docs/`, `installer/`, `registry/`, `skills/` — Éléments projet
- `tests/` (archivé mais conservé pour référence)
- `tools/` (archivé mais conservé pour utilitaires)

## Structure cible après nettoyage (résumé)

6 packages Python (avec __init__.py) :
- `apps/`, `boot/`, `core/`, `kernel/`, `modules/`, `ui/`

4 modules Python (sans __init__.py, mais importés) :
- `bus/`, `edge/`, `voice/`, `scripts/`

6 dossiers de projet (référencés) :
- `config/`, `data/`, `desktop/`, `docs/`, `installer/`, `registry/`, `skills/`

3 dossiers archivés (données historiques ou utilitaires) :
- `legacy/`, `tests/`, `tools/`

Éléments conservés en racine :
- Fichiers de configuration (.cursorrules, .gitattributes, .gitignore, *.cfg, *.json, *.toml, *.yml)
- Fichiers d'entrée (os.py, gaia_opal_run.py, GaiaLauncher.pyw, supervisor.py, leaf_connect.py)
- Documentation (README.md, SECURITY.md)
- Licence (LICENSE)
- Dépendances (requirements.txt, pyproject.toml, opencode.json)
- Manifeste (VERSION_MANIFEST.json)
