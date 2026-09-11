# Gaia-OS / Gaia-Opal

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11–3.12](https://img.shields.io/badge/python-3.11%E2%80%933.12-blue.svg)](pyproject.toml)
[![Rust optionnel](https://img.shields.io/badge/rust-optionnel-orange.svg)](rust_core/Cargo.toml)

**Version canonique :** [`VERSION`](VERSION) → **`1.0_Final`** (aussi `pyproject.toml`).  
Un libellé marketing « v11.0.0 » apparaît encore dans d’anciens docs (`docs/RELEASE.md`) ; ce n’est **pas** la version du fichier `VERSION`.

**Gaia-OS** : noyau local (`kernel/`, `os.py`, services, ToolRegistry).  
**Gaia-Opal** : interface bureau **PyQt6**, compagnon **Ga-ia**, **offline-first**, **Trust=0**, UI en français.  
**Gaia-Supervisor** : nom historique du dépôt ; API web `supervisor.py` **opt-in** (`GAIA_ALLOW_WEB=1`).

Le même dépôt cible **Windows** (PC-Puissance, UI / compute) **et Linux / Omarchy** (Mini-PC, tablette). Ce n’est **pas un projet Windows-only**.

| Rôle | OS visé | Entrée | Validé dans cet audit cloud (Linux) |
|------|---------|--------|-------------------------------------|
| PC-Puissance — UI PyQt6 + compute | **Windows** | `Lancer-GaiaOpal.bat` → `_boot.bat` → `gaia_opal_run.py` | Scripts **présents**, **non exécutés** (pas de Windows ici) |
| Même UI depuis un checkout Linux | **Linux / Omarchy** | `./scripts/launch-gaia-opal.sh` ou `python3 gaia_opal_run.py` | Kernel `os.py native` jusqu’à `state=running` ; **fenêtre non validée visuellement** |
| Mini-PC — Gaia-OS + Qdrant + RAG | **Linux / Omarchy** | `deploy/mini-pc/` (`setup.sh`, docker Qdrant `:6333`, systemd `gaia-rust` `:8080`) | **Non exécuté** (pas d’Omarchy matériel, pas de binaire rust buildé) |
| Tablette affichage | **Linux / Omarchy** | `deploy/tablette/setup.sh` | **Non exécuté** |
| iPhone | iOS | `deploy/iphone/` | **Non validé** |

Binaires natifs versionnés : `modules/gaia_network.dll` (PE32+ Windows) **et** `modules/libgaia_network.so` (ELF x86-64 Linux). macOS `.dylib` : nom prévu dans `gaia_ffi.py`, **fichier absent** du git.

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

Prérequis communs : Python **3.11 ou 3.12**, venv, `pip install -r requirements.txt`. Ollama est **optionnel** pour le chat (`http://127.0.0.1:11434` par défaut, ou `http://10.0.0.1:11434` si le LLM est sur le PC-Puissance). Rust est **optionnel**. PyQt6 est requis pour l’UI bureau.

### Linux / Omarchy

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export GAIA_BASE="$(pwd)"          # ou $HOME/Gaia pour des données hors dépôt
./scripts/launch-gaia-opal.sh      # recommandé (ne force plus DISPLAY/:1 ni le SIM)
# ou
python3 gaia_opal_run.py
# ou
python3 os.py native
# nœud isolé (équivalent de Lancer-GaiaOpal-Standalone.bat)
./scripts/launch-gaia-opal-standalone.sh
```

Mini-PC (Qdrant + RAG + rust-core) — scripts **présents**, **non joués ici** :

```bash
# depuis le Mini-PC Omarchy
cd deploy/mini-pc
# ./setup.sh                    # Arch/Omarchy ; clone /opt/gaia-supervisor
# docker compose up -d          # Qdrant :6333 + rag_server :8000
# sudo systemctl start gaia-rust   # :8080 — binaire non buildé dans cet audit
```

Tests headless (cette machine) : `QT_QPA_PLATFORM=offscreen`. Sur un vrai bureau Omarchy, **ne pas** exporter `xcb` ni `DISPLAY=:1` — Qt suit Wayland/X11.

### Windows (PC-Puissance)

```bat
Install-Gaia.bat
Lancer-GaiaOpal.bat
Lancer-GaiaOpal-Mode-Simple.bat
Lancer-GaiaOpal-Mode-Expert.bat
```

Chaîne réelle : lanceur → `scripts/launchers/_boot.bat` → `gaia_opal_run.py` → `os.py native` → `gaia_opal.py`.  
Variante PC seul (mesh coupé) : `Lancer-GaiaOpal-Standalone.bat`.

Installateur MSI / Inno / `pythonw` : **Windows seulement**. Équivalent sources Linux : venv + script `.sh` ci-dessus.

Web legacy (les deux OS) : `GAIA_ALLOW_WEB=1` puis `python os.py web` (port **8001**, hôte `127.0.0.1` par défaut). **Non testé** dans l’audit cloud.

### Build EXE (Windows — non exécuté ici)

```bash
pyinstaller build_opal.spec --noconfirm --clean
```

Linux n’a pas d’équivalent MSI dans ce dépôt. Paquetage Mini-PC : binaire `gaia-rust-core` + systemd (`deploy/mini-pc/gaia-rust.service`), **non compilé ici**.

---

## Tester

Même suite sur les deux OS (offscreen obligatoire sans affichage) :

```bash
python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  python -m pytest tests/ -q -m "not slow and not network"
python os.py audit
```

Windows : `set QT_QPA_PLATFORM=offscreen` puis les mêmes modules. Les `.bat` de test GUI (`Lancer-Tests-GUI.bat`) **n’ont pas été exécutés** ici.

Dernier run CI-like (Linux cloud, offscreen, 2026-09-11) : **817 passed / 24 failed**. Détail : [`TEST_LOG.md`](TEST_LOG.md), [`docs/TESTS.md`](docs/TESTS.md).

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

Plan d’adressage **écrit dans le dépôt** (exemples / `deploy/` / templates) — **pas vérifié comme un réseau physique vivant** dans cet environnement.

| Rôle | OS visé | IP d’exemple | Fichiers |
|------|---------|--------------|----------|
| PC-Puissance (UI / compute / Ollama lourd) | Windows | `10.0.0.1` | `gaia.json.example`, `installer/config/gaia.windows.json`, `deploy/pc-puissance/` |
| Mini-PC (IA centrale / RAG / Qdrant) | Linux Omarchy | `10.0.0.2` | `installer/config/gaia.omarchy.json`, `deploy/mini-pc/` |
| Tablette (affichage) | Linux Omarchy | `10.0.0.10` | `installer/config/gaia.tablet.json`, `deploy/tablette/` — `tablet_ip` **vide** par défaut |
| iPhone | iOS (doc `deploy/iphone/`) | `10.0.0.11` | **non validé** ici |

Mesh déclaré dans `gaia_common.cfg` : nœuds `pc-puissance`, `mini-pc` ; `gateway: "10.0.0.1"` ; `link_policy: "rj45_only"`.  
Sous-réseau d’exemple : `10.0.0.0/24`. Lien **RJ45 direct** PC ↔ Mini-PC (politique code) ; Wi‑Fi / mesh radio **ne sont pas** le lien cluster (`rj45_only`). Un benchmark simulé existe (`benchmark_network_simulated.py`) — ce n’est pas une mesure LAN.

Les README sous `deploy/` parlent parfois d’une « UI HTTP `:8080` » sur le PC-Puissance. Dans le **code actuel**, Gaia-Opal est **PyQt6 natif** (pas un serveur UI :8080). Le port **8080** est celui de `gaia-rust-core` (`0.0.0.0`). L’API web `supervisor.py` est **8001** opt-in. Les `setup.ps1` / `setup.sh` de `deploy/` **n’ont pas été exécutés** ici.

### Ports (défauts code / templates)

| Service | Défaut | Où / activation |
|---------|--------|-----------------|
| Ollama | `11434` | Template installateur : `127.0.0.1` ; `gaia.json.example` : `10.0.0.1:11434` (LLM sur PC-Puissance) |
| API web `supervisor.py` | `127.0.0.1:8001` | `GAIA_ALLOW_WEB=1` — les deux OS |
| Rust Core HTTP | `0.0.0.0:8080` | `rust_core/src/cli.rs` — Mini-PC `--role rag` ; PC `--role compute` |
| Qdrant | `127.0.0.1:6333` | Mini-PC `deploy/mini-pc/docker-compose.yml` ; `qdrant_enabled` **false** par défaut |
| RAG HTTP | `:8000` | `deploy/mini-pc/docker-compose.yml` (`gaia-rag`) — **non joué** ici |
| MQTT heartbeat | `127.0.0.1:1883` | `mqtt_enabled` **false** (templates Windows, Omarchy, tablette) |
| NATS (bus) | `nats://127.0.0.1:4222` | `bus/README.md` ; `nats-py` **commenté** dans `requirements.txt` — **non testé** |
| Unreal Remote Control | `127.0.0.1:30010` | Pont optionnel |

Rôles CLI Rust (source, non exécutés) : `--role compute\|rag\|display\|mobile`. Exemple Mini-PC : `gaia-rust-core --port 8080 --role rag`. Routes dans `rust_core/src/main.rs` : `GET /health`, `GET /mesh/devices`, `POST /mesh/ping` (plus vector/JWT).

### Windows vs Omarchy (réseau / comm — fichiers, pas un LAN mesuré)

| | **Windows (PC-Puissance)** | **Linux / Omarchy (Mini-PC, tablette)** |
|--|---------------------------|------------------------------------------|
| Profil installateur | `installer/config/gaia.windows.json` : `self_name=pc-puissance`, `self_ip=10.0.0.1`, `peer_ip=10.0.0.2`, `register_as_node=true` | `gaia.omarchy.json` : nœud `isolated`, `register_as_node=false` ; tablette : `gaia.tablet.json`, `tablet_ip=""` |
| Ollama LAN | Pare-feu d’exemple `scripts/security/configure_ollama_rj45.ps1` (10.0.0.1 ← 10.0.0.2) — **Windows only, non exécuté ici** | Client vers `http://10.0.0.1:11434` si le LLM est sur le PC ; embeddings locaux Mini-PC `:11434` dans `docker-compose` |
| FFI réseau | `modules/gaia_network.dll` | `modules/libgaia_network.so` |
| Série ESP32 | `COM3` | `/dev/ttyUSB0` (voir `.env.gaia-real.example`) |
| Données | `%USERPROFILE%\Gaia` (MSI) ou `%CD%` (dev) | `$HOME/Gaia` ou racine du dépôt (`GAIA_BASE`) |
| Bus NATS | Exemple historique Windows dans `bus/README.md` (chemin machine) | Même `NATS_URL` ; serveur **non embarqué** |
| Standalone | `Lancer-GaiaOpal-Standalone.bat` → `GAIA_MESH_DISABLED=1`, Ollama `127.0.0.1` | `./scripts/launch-gaia-opal-standalone.sh` (même variables) |

Copier [`gaia.json.example`](gaia.json.example) vers `config/gaia.json` (fichier **non versionné**, secrets interdits). Variables d’activation backends : [`.env.gaia-real.example`](.env.gaia-real.example). Plan 4 devices : [`deploy/README.md`](deploy/README.md) (**scripts non exécutés**, claims UI HTTP à recouper avec le tableau ci-dessus).

---

## Rust

Deux arbres :

- `rust_core/` — binaire **`gaia-rust-core`** (Axum + clap), version crate `0.1.0`
- `rust/` — workspace de crates (réseau, chat, etc.)

Pont Python : `modules/gaia_ffi.py` / `modules/gaia_rust_bridge.py` (`native_lib_name()`).  
Fichiers présents : `modules/gaia_network.dll` (PE32+ x86-64, Windows) et `modules/libgaia_network.so` (ELF x86-64, Linux). Compilation : `python scripts/build_dll.py` (choisit `.dll` ou `.so` selon l’OS) — **non exécuté** ici.  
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
├── scripts/launch-gaia-opal-standalone.sh
└── docs/
```

---

## Roadmap (aspirationnel — pas des livrables validés)

Présent **dans le code**, usage réel **non prouvé** ici : voix TTS/STT, vision caméra, génération d’images, mesh RJ45, sync tablette/iPhone, plugins tiers, Qdrant.

Hors checkout ou non tenus à jour : `README.en.md`, `CHANGELOG.md`, `LANCER.md`. Le HTML de la galerie screenshots parle encore de « v11.0.0 ».

---

## Licence

MIT — voir [`LICENSE`](LICENSE).
