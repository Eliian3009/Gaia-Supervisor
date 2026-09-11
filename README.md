# Gaia-OS / Gaia-Opal

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11–3.12](https://img.shields.io/badge/python-3.11%E2%80%933.12-blue.svg)](pyproject.toml)
[![Rust optionnel](https://img.shields.io/badge/rust-optionnel-orange.svg)](rust_core/Cargo.toml)

**Version canonique :** [`VERSION`](VERSION) → **`1.0_Final`** (aussi `pyproject.toml`).  
Un libellé marketing « v11.0.0 » apparaît encore dans d’anciens docs (`docs/RELEASE.md`) ; ce n’est **pas** la version du fichier `VERSION`.

**Gaia-OS** : noyau local (`kernel/`, `os.py`, services, ToolRegistry).  
**Gaia-Opal** : interface bureau **PyQt6**, compagnon **Ga-ia**, **offline-first**, **Trust=0**, UI en français.  
**Gaia-Supervisor** : nom historique du dépôt ; API web `supervisor.py` **opt-in** (`GAIA_ALLOW_WEB=1`).

Le même dépôt cible **Windows** (PC-Puissance, UI / compute) **et Linux / Omarchy** (Mini-PC, tablette). Ce n’est pas un projet Windows-only.

> Dépôt : [github.com/Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor)  
> Doc index : [`docs/README.md`](docs/README.md) · État mesuré : [`ETAT-PROJET.md`](ETAT-PROJET.md) · Contribuer : [`CONTRIBUTING.md`](CONTRIBUTING.md)

---

## Statut (mesuré le 2026-09-11, Linux cloud)

| | **Fait / dans le code** | **Pas une preuve d’usage réel** |
|---|---|---|
| Apps UI | **34** panneaux enregistrés dans `apps/registry.py` | L’UI n’a pas été validée visuellement ici |
| Tests Python | Suite `tests/` : **817 passed**, 24 failed, 15 skipped (CI-like offscreen) | Les 24 échecs GUI / plugins / Qdrant restent |
| Tests Rust | Sources dans `rust/` et `rust_core/` | `cargo test --offline` **non validé** (crate `axum` absente) |
| Build EXE | Spec `build_opal.spec` (nom `Gaia-Opal-1.0_Final`) | PyInstaller **non exécuté** ici |
| Rust Core HTTP | CLI `gaia-rust-core` définie dans `rust_core/src/cli.rs` ; `modules/gaia_network.dll` (3,5 Mo) et `modules/libgaia_network.so` (3,0 Mo) **présents dans le git** | Binaire Rust **non compilé** ici ; chargement FFI **non validé** (sous `GAIA_TEST_MODE=1` le SO n’est pas chargé) |
| TODO | Des `TODO` existent encore dans le code | Ne pas afficher « TODO 0 » |

Publication publique : encore **en attente** selon [`docs/PUBLICATION.md`](docs/PUBLICATION.md) (validation terrain Windows non faite dans cet environnement).

---

## Produit

Compagnon IA **local**, pensé pour un usage familial / bureau. Conversation via **Ollama** (si le service tourne). Trust=0 : les actions sortantes passent par confirmation UI / jetons.

**Validé ici :** imports smoke, compile Python, boot kernel `os.py native` jusqu’à `state=running`, présence de `GaiaOpalWindow`.  
**Non validé ici :** chat Ollama live, RAG sémantique live, pentest réel, mail, mesh multi-nœuds, UI manuelle.

---

## Lancer

Prérequis : Python **3.11 ou 3.12**, venv, `pip install -r requirements.txt`. Ollama est **optionnel** pour le chat (`http://127.0.0.1:11434` par défaut). Rust est **optionnel**.

### Linux / Omarchy (dev) — commandes exécutées

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
python3 gaia_opal_run.py          # recommandé
# ou
python3 os.py native
# ou
./scripts/launch-gaia-opal.sh
```

### Windows

```bat
Install-Gaia.bat
Lancer-GaiaOpal.bat
Lancer-GaiaOpal-Mode-Simple.bat
Lancer-GaiaOpal-Mode-Expert.bat
```

Chaîne réelle : lanceur → `scripts/launchers/_boot.bat` → `gaia_opal_run.py` → `os.py native` → `gaia_opal.py`.  
Variante PC seul (mesh coupé) : `Lancer-GaiaOpal-Standalone.bat`.

Web legacy : `GAIA_ALLOW_WEB=1` puis `python os.py web` (port **8001**, hôte `127.0.0.1` par défaut). **Non testé** dans l’audit cloud.

### Build EXE (non exécuté ici)

```bash
pyinstaller build_opal.spec --noconfirm --clean
```

---

## Tester

```bash
python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  python -m pytest tests/ -q -m "not slow and not network"
python os.py audit
```

Dernier run CI-like (Linux, offscreen, 2026-09-11) : **817 passed / 24 failed**. Détail : [`TEST_LOG.md`](TEST_LOG.md), [`docs/TESTS.md`](docs/TESTS.md).

---

## Applications (registre)

**34 apps** dans `apps/registry.py`, groupées comme `EXPERT_NAV_GROUPS` :

| Groupe | Apps |
|--------|------|
| Ga-ia | `cube`, `gaia_hub` |
| Parler & Créer | `chat`, `voice`, `creation_hub`, `dreams`, `imagegen`, `studio3d` |
| Quotidien | `agenda`, `mail`, `notes`, `contacts`, `files` |
| Connectivité | `network`, `connection_hub` |
| Sécurité | `pentest_hub`, `plugins`, `skills`, `codegraph` |
| Ops | `autopilot`, `fleet`, `deploy`, `terminal`, `github`, `unreal` |
| Environnement | `home`, `vision`, `sense`, `world`, `health` |
| Savoir | `knowledge`, `rag` |
| Système | `settings`, `system` |

Liste détaillée : [`docs/APPS.md`](docs/APPS.md).

**Pentest Hub** (`apps/pentest_hub/panel.py`) : **13 onglets** dans le code (Scan, Exploit, Bruteforce, Web, Réseau, Post-Exploit, Batch, Rapport, OSINT, Autopilot, Cluster, CTF, Voix). Ce sont des boutons UI qui lancent des commandes locales sous Trust=0 — **aucun pentest réel n’a été exécuté** dans cet audit.

**RAG** (`apps/rag/`, `modules/rag_docs.py`) : index local PDF/DOCX/TXT/MD/CSV/JSON/LOG ; Qdrant **désactivé par défaut** (`qdrant_enabled: false`, URL `http://127.0.0.1:6333`). Recherche sémantique live **non validée**.

Captures d’écran versionnées (PNG 1200×800) dans `docs/validation/screenshots/` — **une par app** du registre, plus `00-expert-chat.png` et `cube-voice-image.png`. Elles n’ont pas été revérifiées visuellement dans l’audit cloud.

| Cube | Ga-ia | Chat | Réseau |
|------|-------|------|--------|
| ![Cube](docs/validation/screenshots/cube.png) | ![Ga-ia](docs/validation/screenshots/gaia_hub.png) | ![Chat](docs/validation/screenshots/chat.png) | ![Réseau](docs/validation/screenshots/network.png) |

| Pentest Hub | RAG | Création | Terminal |
|-------------|-----|----------|----------|
| ![Pentest](docs/validation/screenshots/pentest_hub.png) | ![RAG](docs/validation/screenshots/rag.png) | ![Création](docs/validation/screenshots/creation_hub.png) | ![Terminal](docs/validation/screenshots/terminal.png) |

Galerie HTML : [`docs/validation/screenshots/index.html`](docs/validation/screenshots/index.html) (le HTML dit encore « v11.0.0 / 12 onglets » — texte obsolète).

---

## Réseau et communication (config du dépôt)

Plan d’adressage **écrit dans le dépôt** (exemples / `deploy/`) — **pas vérifié comme un réseau physique vivant** dans cet environnement.

| Rôle | OS visé | IP d’exemple | Fichiers |
|------|---------|--------------|----------|
| PC-Puissance (UI / compute / Ollama lourd) | Windows | `10.0.0.1` | `gaia.json.example`, `installer/config/gaia.json.template`, `deploy/pc-puissance/` |
| Mini-PC (IA centrale / RAG) | Linux Omarchy | `10.0.0.2` | idem + `deploy/mini-pc/` |
| Tablette (affichage) | Linux Omarchy | `10.0.0.10` | `deploy/tablette/` — `tablet_ip` vide par défaut |
| iPhone | iOS (doc `deploy/iphone/`) | `10.0.0.11` | **non validé** ici |

Mesh déclaré dans `gaia_common.cfg` : nœuds `pc-puissance`, `mini-pc` ; `gateway: "10.0.0.1"` ; `link_policy: "rj45_only"`.

### Ports (défauts code / templates)

| Service | Défaut | Activation |
|---------|--------|------------|
| Ollama | `127.0.0.1:11434` (`ollama_base`) | Processus Ollama externe |
| API web `supervisor.py` | `127.0.0.1:8001` | `GAIA_ALLOW_WEB=1` |
| Rust Core HTTP | `0.0.0.0:8080` (`rust_core/src/cli.rs`) | Binaire `gaia-rust-core` (non buildé ici) |
| Qdrant | `127.0.0.1:6333` | `qdrant_enabled` **false** par défaut |
| MQTT heartbeat | `127.0.0.1:1883` | `mqtt_enabled` **false** par défaut |
| NATS (bus) | `nats://127.0.0.1:4222` (`bus/README.md`) | `nats-py` commenté dans `requirements.txt` — **non testé** |
| Unreal Remote Control | `127.0.0.1:30010` | Pont optionnel |

Rôles CLI Rust (source, non exécutés) : `--role compute|rag|display|mobile`. Exemple Mini-PC : `gaia-rust-core --port 8000 --role rag`.

Copier [`gaia.json.example`](gaia.json.example) vers `config/gaia.json` (fichier **non versionné**, secrets interdits). Variables d’activation backends : [`.env.gaia-real.example`](.env.gaia-real.example).

En **standalone Windows**, `Lancer-GaiaOpal-Standalone.bat` pose `GAIA_MESH_DISABLED=1` et Ollama sur `127.0.0.1`.

---

## Rust

Deux arbres :

- `rust_core/` — binaire **`gaia-rust-core`** (Axum + clap), version crate `0.1.0`
- `rust/` — workspace de crates (réseau, chat, etc.)

Pont Python : `modules/gaia_ffi.py` / `modules/gaia_rust_bridge.py`.  
Fichiers présents : `modules/gaia_network.dll` (3,5 Mo, Windows) et `modules/libgaia_network.so` (3,0 Mo, ELF x86-64).  
Sous `GAIA_TEST_MODE=1` le FFI **ne charge pas** ces binaires. Chargement / Wi-Fi réel **non validé** dans l’audit Linux.

---

## Trust=0 (contrat code)

- Config via `GAIA_BASE` / `core.gaia_common` — pas de chemin machine en dur dans les lanceurs restaurés
- Actions sortantes : confirmation UI + jetons (`core/confirm_tokens.py`)
- API outils : `{"ok": true, ...}` / `{"ok": false, "error": "..."}`
- Web et HF Spaces **opt-in**

Le panneau Pentest Hub **n’est pas** un audit de sécurité du produit lui-même (`core/security_audit.py` existe à part ; ses tests V157 sont actuellement désynchronisés).

---

## Structure du dépôt (fichiers présents)

```
Gaia-Supervisor/
├── VERSION                 # 1.0_Final
├── gaia_opal.py            # GaiaOpalWindow (PyQt6)
├── gaia_opal_run.py        # Lanceur recommandé
├── os.py                   # Boot kernel + native|web|audit
├── supervisor.py           # API web opt-in
├── build_opal.spec
├── gaia.json.example
├── gaia_common.cfg         # Mesh RJ45 (pc-puissance / mini-pc)
├── apps/registry.py        # 34 AppSpec
├── apps/pentest_hub/
├── apps/rag/
├── modules/                # Ponts Python (FFI, RAG, réseau, …)
├── ui/
├── kernel/
├── core/
├── rust/  rust_core/
├── skills/                 # SKILL.md (dont pentest-lab/*)
├── tests/
├── installer/              # Setup-Gaia.ps1, templates config
├── deploy/                 # Plans 4 devices (non validés ici)
├── scripts/launch-gaia-opal.sh
└── docs/
```

---

## Roadmap (aspirationnel — pas des livrables validés)

Présent **dans le code**, usage réel **non prouvé** ici : voix TTS/STT, vision caméra, génération d’images, mesh RJ45, sync tablette/iPhone, plugins tiers, Qdrant.

Hors checkout ou non tenus à jour : `README.en.md`, `CHANGELOG.md`, `LANCER.md`. Le HTML de la galerie screenshots parle encore de « v11.0.0 ».

---

## Licence

MIT — voir [`LICENSE`](LICENSE).
