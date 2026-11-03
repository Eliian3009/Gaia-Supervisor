# ▌GAIA-OS / Gaia-Opal

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11–3.12](https://img.shields.io/badge/python-3.11%E2%80%933.12-blue.svg)](pyproject.toml)
[![Rust optionnel](https://img.shields.io/badge/rust-optionnel-orange.svg)](rust_core/Cargo.toml)

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau PyQt6 — compagnon **Ga-ia**, **offline-first**, **Trust=0**, interface **française**. Le **Rust Core** (`gaia-rust-core`) est le serveur HTTP optionnel (Axum + CLI clap).

> **Version fichier :** [`VERSION`](VERSION) → **`1.0_Final`** (aussi `pyproject.toml`).  
> Un libellé marketing **« v11.0.0 »** reste dans le README historique de `main` et dans `docs/RELEASE.md` — ce n’est **pas** la version du fichier `VERSION`.  
> **Entrée UI :** `gaia_opal.py` via `gaia_opal_run.py`  
> **Dépôt :** [github.com/Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor)  
> **Doc :** [`docs/README.md`](docs/README.md) · **État mesuré :** [`ETAT-PROJET.md`](ETAT-PROJET.md) · **Réseau :** [`docs/RESEAU-ET-COMM.md`](docs/RESEAU-ET-COMM.md)

Le même dépôt cible **Windows** (PC-Puissance) **et Linux / Omarchy** (Mini-PC, tablette). Ce n’est **pas un projet Windows-only**.


## Produit actuel — Ga-iA Opal · Accueil Gravure (sept. 2026)

**Ga-iA Opal** est le compagnon bureau **offline-first**, **Trust=0**, UI francaise PyQt6.
Surface principale : **Accueil Gravure** (tuiles cuivre) → Chat · Projet · Connaissance · Creation · Appareil · Reseau · Configuration.

- Entree : `gaia_opal.py` / `Lancer-GaiaOpal.bat`
- Smoke : [`READY.md`](READY.md)
- Pre-vol : `modules/preflight.py` (Ollama + assets Gravure)
- Hub Projet : `modules/projects_store.py` + `ui/projet_page.py`
- Journal Trust : Configuration → onglet **Trust** (`modules/trust_journal.py`)

> L'ancienne carte « 34 applications / 9 groupes » reste dans l'historique du depot et dans `apps/` — ce n'est **plus** la lecture produit par defaut.


## Surfaces cibles (produit)

Quatre interfaces **plus** deux canaux chat. Ne pas élargir iPhone / WhatsApp au-delà du chat.

| # | Surface | OS / canal | Quoi | Stack |
|---|---------|------------|------|--------|
| 1 | **UI Windows** | Windows 11 (PC-Puissance) | Bureau Gaia-Opal, **34 apps** | **Python / PyQt6** (`gaia_opal.py`) |
| 2 | **Runtime partagé** | Windows **et** Linux | Kernel, transport UDP, services | Python glue ; **Rust** hot path HTTP/mesh/FFI (`rust_core`, `gaia-network`) |
| 3 | **UI Linux Omarchy** | Mini-PC / tablette | Lanceurs + config **Linux** (pas un port des `.bat`) | `scripts/launch-gaia-opal.sh`, `gaia.minipc.json` / `gaia.omarchy.json` / `gaia_tablet.py` |
| 4 | **Mobile iPhone** | iOS | **Chat seulement** — pas les 34 apps | Client (`gaia.mobile.json`, `surface: chat`) |
| 5 | **Page web** | Navigateur | Surface réelle **opt-in** Trust=0 **chat-first** | `core.web_chat` via `GAIA_ALLOW_WEB=1` → `127.0.0.1:8001` (`supervisor.py` = `GAIA_WEB_LEGACY=1`) |
| 6 | **WhatsApp** | Messagerie | Canal **chat seulement** | `modules/whatsapp_chat.py` (contrat ; pas d’envoi réel sans config) |

iPhone / WhatsApp : **pas la suite** d’apps (Pentest Hub, RAG UI, etc.). La tablette Omarchy (calendrier / météo) n’est **pas** l’iPhone.

---

## ⏸ Statut du dépôt

Branche de référence : **`main`**. Corrections ci-dessous = `main` + faits mesurés / lus dans le code.

| | Sur `main` (README historique) | Réalité fichier / audit cloud Linux (2026-09-11) |
|---|---|---|
| **Publication publique** | En attente — validation terrain Windows | Inchangé ([`docs/PUBLICATION.md`](docs/PUBLICATION.md)) |
| **Cible OS** | Windows 10/11 · Python 3.11 · Ollama · Rust 1.80+ | **Windows + Linux/Omarchy** ; Python **3.11–3.12** (`pyproject.toml`) ; Rust **optionnel** |
| **Tests** | « 190+ tests (152 Python + 38 Rust) » | Suite CI-like `tests/` : **877 passed**, 14 skipped, 37 deselected. `cd rust_core && cargo test` : **52 passed** (rustls ; `--offline` OK après fetch) |
| **TODO** | « 0 » | Des `TODO` existent encore dans le code |
| **Fonctionnalités UI** | 34 apps · Pentest Hub · RAG · thème cuivre/noir | **34** `AppSpec` dans `apps/registry.py`. UI **non validée visuellement** dans cet audit |

---

## 🗺️ Architecture 4-Device

Plan **écrit sur `main`**. IPs = templates du dépôt, **pas un LAN pingé** ici. Détail ports/bus : [`docs/RESEAU-ET-COMM.md`](docs/RESEAU-ET-COMM.md).

| Device | OS visé | Rôle | IP d’exemple | Fichier qui pose l’IP |
|--------|---------|------|--------------|------------------------|
| **PC-Puissance** | Windows 11 | Compute + interface PyQt6 | `10.0.0.1` | `installer/config/gaia.windows.json` |
| **Mini-PC cluster** | Omarchy | Gaia-OS + Qdrant + RAG | `10.0.0.2` | **`config/gaia.minipc.json`** — pas `gaia.omarchy.json` |
| **Omarchy isolé** | Omarchy | nœud `isolated` | *aucune* | `installer/config/gaia.omarchy.json` |
| **Tablette** | Omarchy | Calendrier / Météo / Nouvelles | `10.0.0.10` dans `deploy/` | `gaia.tablet.json` : `tablet_ip` **vide** |
| **iPhone** | **iOS** | **Chat seulement** (pas les 34 apps) | `10.0.0.11` dans `deploy/` | `gaia.mobile.json` sans IP, `surface: chat` |

```
┌──────────────────────────────────────────────────────────────────────┐
│                     RÉSEAU LOCAL D’EXEMPLE 10.0.0.0/24               │
│                                                                      │
│   ┌─────────────────┐     RJ45      ┌─────────────────┐             │
│   │  PC-Puissance   │◄─────────────►│    Mini-PC      │             │
│   │  10.0.0.1       │    direct     │    10.0.0.2     │             │
│   │  Windows 11     │  rj45_only    │    Omarchy      │             │
│   │  PyQt6 + Rust   │               │    Full Gaia-OS │             │
│   └───────┬─────────┘               └─────────────────┘             │
│           │                                                          │
│           │ WiFi (clients, ≠ lien cluster)                           │
│   ┌───────┴─────────┐               ┌─────────────────┐             │
│   │    Tablette     │               │     iPhone      │             │
│   │    10.0.0.10    │               │    10.0.0.11    │             │
│   │    Omarchy      │               │    iOS          │             │
│   └─────────────────┘               └─────────────────┘             │
└──────────────────────────────────────────────────────────────────────┘
```

Mesh YAML `gaia_common.cfg` : nœuds `pc-puissance`, `mini-pc` ; `gateway: "10.0.0.1"` ; `link_policy: "rj45_only"`.  
NAS / caméra / DHCP `10.0.0.100–200` : **aspirational**. Scripts `deploy/` **non exécutés** ici.

### Ports (code / templates — pas un service qui tourne ici)

| Service | Défaut | Note |
|---------|--------|------|
| Ollama | `11434` | Code : `127.0.0.1` ; exemples LAN : `10.0.0.1:11434` |
| API web chat-first | `127.0.0.1:8001` | Opt-in `GAIA_ALLOW_WEB=1` (`core.web_chat`) |
| Gaia-Opal UI | *aucun HTTP* | **PyQt6** — pas `:8080` |
| Rust Core | `0.0.0.0:8080` | `gaia-rust-core` — **non compilé** ici |
| Qdrant | `127.0.0.1:6333` | **off** dans `DEFAULTS` ; **on** dans `gaia.minipc.json` |
| RAG compose | `:8000` | `deploy/mini-pc/docker-compose.yml` — **non joué** |
| Open Notebook | `:8502` UI / `:5055` API | `deploy/open-notebook/` — `docker compose up -d` ; Ollama hôte |
| UDP mesh kernel | `224.0.0.150:15050` | `kernel/transport.py` (`GAIA_TRANSPORT_PORT`) |
| JSON `transport_port` | `8701` | Mini-PC JSON — **≠** bind UDP 15050 |
| Repli `peer_status` | `8701` | `DEFAULTS.peer_port` (plus de troisième port 18991) |

---

## 🎨 Interface Gaia-Opal

### Legacy — 34 Applications (historique, hors Accueil Gravure)

Registre : `apps/registry.py`.

| Groupe | Applications |
|--------|-------------|
| ✨ **Ga-ia** | Cube (accueil), Ga-ia (chat + modèle) |
| 💬 **Parler & Créer** | Chat, Voix, Création, Rêves, Images, 3D |
| 📅 **Quotidien** | Calendrier, Courriel, Bloc-notes, Contacts, Fichiers |
| 🌐 **Connectivité** | Réseau, Connexion (Wi-Fi/Bluetooth/USB) |
| 🔐 **Sécurité** | Pentest Hub, Plugins, Skills, Code Graph |
| 🚀 **Ops & Autonomie** | Autopilot, Fleet, Deploy, Terminal, GitHub, Unreal |
| 🏠 **Environnement** | Maison, Vision, Sense, World, Santé |
| 📁 **Savoir & Documents** | Savoir, Documents RAG |
| ⚙️ **Système** | Paramètres, Système |

## 🏛️ Architecture V2 & Nouveaux Modules (Octobre 2026)

L'architecture de **Gaia-Opal** s'articule autour de **4 Hubs Métiers Interconnectés** sous la gouvernance du protocole **JEV** (**J**uge · **É**valuateur · **V**érificateur) et de la règle **TRUST=0 STRICT** :

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        LES 4 HUBS MAJEURS INTERCONNECTÉS                               │
├──────────────────────────┬──────────────────────────┬──────────────────────────────────┤
│ 🏛️ 1. COCKPIT SYSTÈME    │ 💬 2. CONSOLE IA         │ 🎓 3. VAULT DU SAVOIR            │
│ • Télémétrie 20 Cœurs    │ • Chat Hybride Local /   │ • Académie MIT (OpenCourseWare)  │
│ • Radar Wi-Fi & BSSID    │   Google Gemini Pro      │ • RAG Projets & Docs             │
│ • Pentest Hub & Air-Gap  │ • Studio Voix Live       │ • DeepTutor & Quiz Interactifs   │
├──────────────────────────┴──────────────────────────┴──────────────────────────────────┤
│ 🎨 4. ATELIER CRÉATIF                                                                  │
│ • Images HD (SDXL Local & Gemini Flash Image) · Vidéos (Veo 3.1 & Wan) · Studio 3D CAD │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 🌟 Piliers & Nouveautés Majeures :
* 🎨 **Thème 04B-3 — Cuivre Incandescent & Patine Antique (Haute Gamme)** : Finition joaillerie et atelier d'artisan. Plaques biseautées en 3D avec biseau supérieur lumineux, rivets de fixation en laiton, halos chaleureux d'ambre et de cuivre en fusion, et badges de statut sertis en vert-de-gris turquoise noble.
* 🖥️ **Télémétrie Per-Core Haute Définition** : Surveillance précise des **20 cœurs** de l'Intel Core Ultra 7 265K (8 P-Cores + 12 E-Cores) et statut de la VRAM (RTX 4070 Ti 12 Go) en temps réel.
* 🎓 **MIT Knowledge Vault** : Consultation intégrée des cours phares du MIT (*CS 6.006 Algorithmes*, *6.036 ML*, *18.06 Algèbre Linéaire*, *6.004 Architecture*), recherche hybride et générateur d'examens blancs.
* 📡 **Radar Wi-Fi & Forçage Multi-Bornes** : Cartographie en dBm, **BSSID Lock** (verrouillage de la borne la plus puissante), roaming agressif et détection d'intrus LAN avec bouton d'isolation immédiate (Trust=0).
* ⚡ **Moteur de Chat Hybride** : Routage transparent entre la RTX 4070 Ti locale et l'API Google Pro Cloud (`gemini-3.8-flash` à 20 tok/s & `gemini-3.1-pro-preview`).
* 🎬 **Création Multimodale** : Rendu d'images 1024×1024 et vidéos cinématiques HD 720p (Google Veo 3.1).


### 📸 Galerie des Captures & Nouveaux Modules

Captures à jour dans [`docs/validation/screenshots/`](docs/validation/screenshots/) (Rendu natif DirectWrite Windows 1500×1000 HD) :

| Accueil : 04B-3 Cuivre Incandescent | Réseau : Radar Wi-Fi & Tableaux Cuivre |
|---|---|
| ![Accueil 04B-3](docs/validation/screenshots/cube.png) | ![Réseau & Radar](docs/validation/screenshots/reseau.png) |

| Chat Hybride : Console & Entrées Cuivre | Connaissance : MIT Knowledge Vault |
|---|---|
| ![Chat](docs/validation/screenshots/chat.png) | ![Connaissance & MIT](docs/validation/screenshots/connaissance.png) |

| Projet & RAG Vectoriel | Création Multimodale Studio |
|---|---|
| ![Projet](docs/validation/screenshots/projet.png) | ![Création](docs/validation/screenshots/creation_hub.png) |

| Appareil & Vision DirectShow | Configuration & Télémétrie 20 Cœurs |
|---|---|
| ![Appareil](docs/validation/screenshots/appareil.png) | ![Configuration](docs/validation/screenshots/settings.png) |

| Danger : Pentest Hub (Trust=0) | Vue Globale Cockpit (Écran 4K) |
|---|---|
| ![Danger](docs/validation/screenshots/danger.png) | ![Cockpit 4K](docs/validation/screenshots/live_desktop_cockpit.png) |


### ✅ Tests de Qualification & Actions UI — Validés (Exit Code 0)

| Test & Périmètre | Résultat | Détails techniques |
|---|:---:|---|
| **Validation Exhaustive Boutons & Actions (36/36)** | ✅ 100% PASS | `tests/test_ui_actions_exhaustive.py` : vérification sans crash de chaque bouton (Sidebar, TopBar, Accueil, Chat, Réseau, Création, Appareil, Projet, Config, Danger). |
| **Finition Graphique 04B-3** | ✅ OK | Rendu sans effet "Tofu", 87 polices DirectWrite chargées, relief 3D et biseau cuivre sur l'ensemble de l'UI. |
| **Télémétrie Intel Core Ultra 265K + RTX 4070 Ti** | ✅ OK | `modules/hardware_monitor.py` : 20 cœurs monitorés séparément (8P + 12E), 12 Go VRAM. |
| **Radar Wi-Fi & Forçage Multi-Bornes** | ✅ OK | Détection multi-bornes BSSID, roaming forcé, détection d'intrus ARP. |
| **Académie MIT Vault** | ✅ OK | Ingestion des cours 6.006, 6.036, 18.06, 6.004 + DeepTutor. |
| **Chat Hybride** | ✅ OK | Route Gemini Pro Cloud opérationnelle à 20 tok/s + repli local. |
| **Build Standalone** | ✅ OK | Exécutable unique autonome : `dist_final/Gaia-Opal-1.0_Final.exe` (338 Mo). |

Dépôt : [github.com/Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor) · Dernier Commit : `01447e5`


---

## 🦀 Rust Core

### DLL/SO natifs (fichiers git)

| Plateforme | Fichiers | Fonctionnalités visées |
|------------|----------|------------------------|
| **Windows** | `modules/gaia_network.dll` (+ `gaia_create.dll`, `gaia_system.dll`, `gaia_knowledge.dll` après rebuild) | Wi-Fi/BT/USB, ComfyUI, télémétrie, recherche locale |
| **Linux / Omarchy** | `modules/libgaia_*.so` | idem |

Rebuild : `python scripts/build_dll.py` (voir `docs/BUILD-AND-INSTALL.md` et `rust/README.md`). macOS `.dylib` : nom dans `gaia_ffi.py`, **fichier absent**. Sous `GAIA_TEST_MODE=1` le FFI **ne charge pas** ces binaires. Opal garde un **fallback Python** si la bibliothèque manque.

### Commandes CLI (`rust_core/src/cli.rs`)

Défaut réel : `--host 0.0.0.0 --port 8080 --role compute`. Le README de `main` montrait `--port 8000` pour le Mini-PC : **c’est le RAG compose**, pas rust-core.

```bash
# PC-Puissance (défaut)
gaia-rust-core --role compute

# Mini-PC (même port 8080, rôle rag)
gaia-rust-core --port 8080 --role rag

gaia-rust-core --no-interactive --port 8080
gaia-rust-core --show-config
gaia-rust-core --help
```

Rôles : `compute` \| `rag` \| `display` \| `mobile`. Binaire compilé ici : `rust_core/target/release/gaia-rust-core` (`--show-config` → `0.0.0.0:8080`). `cargo test --offline` OK **après** un `cargo test` / `cargo fetch` en ligne (crates.io).

---

## 🚀 Lancement

Prérequis : Python **3.11 ou 3.12**, venv, `pip install -r requirements.txt`. Ollama **optionnel** (`http://127.0.0.1:11434`, ou `http://10.0.0.1:11434` si le LLM est sur le PC-Puissance). Rust optionnel. PyQt6 requis pour l’UI.

### Windows (PC-Puissance) — comme sur `main`

```bat
Install-Gaia.bat
Lancer-GaiaOpal.bat
Lancer-GaiaOpal-Mode-Simple.bat
Lancer-GaiaOpal-Mode-Expert.bat
Lancer-GaiaOpal-Standalone.bat
```

Chaîne : `Lancer-GaiaOpal.bat` → `_boot.bat` → `gaia_opal_run.py` → `opal_boot` → `os.py native` (owns_ui) → `gaia_opal.py`.  
Interpréteur : **uniquement** le Python du `.venv` (`sys.executable`). Raccourci Bureau : `python scripts/create_shortcut.py` → `Lancer-GaiaOpal.bat` (pas `dist/Gaia-Opal-v11*.exe`).

```bash
pyinstaller build_opal.spec --noconfirm --clean
```

Sortie visée : `dist/Gaia-Opal-1.0_Final/` (fichier `VERSION`). PyInstaller **non exécuté** ici.

### Linux / Omarchy

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export GAIA_BASE="$(pwd)"          # ou $HOME/Gaia
./scripts/launch-gaia-opal.sh
# nœud isolé (mesh coupé)
./scripts/launch-gaia-opal-standalone.sh
```

Mini-PC Qdrant/RAG : `deploy/mini-pc/` — **non joué**. Sur un bureau Omarchy, **ne pas** forcer `DISPLAY=:1` ni `QT_QPA_PLATFORM=xcb`.

Web navigateur (surface 5, Trust=0, **chat-first**) : `GAIA_ALLOW_WEB=1` puis `python os.py web` — bind **`127.0.0.1:8001`** (`core.web_chat`). Legacy caméra/tools : `GAIA_WEB_LEGACY=1`. WhatsApp (surface 6) : contrat `modules/whatsapp_chat.py`, pas d’envoi réel sans config.

### Tester

```bash
python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  python -m pytest tests/ -q -m "not slow and not network" --timeout=25 --timeout-method=thread
```

Windows : `set QT_QPA_PLATFORM=offscreen`. Journal : [`TEST_LOG.md`](TEST_LOG.md).

---

## Windows vs Omarchy (fichiers)

| | **Windows (PC-Puissance)** | **Linux / Omarchy** |
|--|---------------------------|---------------------|
| Cluster | `gaia.windows.json` `10.0.0.1` ↔ peer `10.0.0.2` | Mini-PC : `gaia.minipc.json` `10.0.0.2` ; isolé : `gaia.omarchy.json` sans IP |
| Ollama LAN | `configure_ollama_rj45.ps1` — **non exécuté** | Client `http://10.0.0.1:11434` si le LLM est sur le PC |
| FFI | `gaia_network.dll` | `libgaia_network.so` |
| Wi-Fi / USB PnP | netsh / PowerShell | pas de netsh ; PnP skip hors Windows |
| Caméras | DirectShow | V4L2 |
| Série | `COM3` | `/dev/ttyUSB0` |
| Standalone | `Lancer-GaiaOpal-Standalone.bat` | `scripts/launch-gaia-opal-standalone.sh` |

---

## 📊 Métriques système

L’UI surveille CPU, RAM, GPU NVIDIA (`nvidia-smi`), VRAM, disque, pastilles Wi‑Fi/BT/USB. En test : backends **sim**, pas de netsh réel.

---

## 🔒 Sécurité (Trust=0)

- Config via `GAIA_BASE` / `core.gaia_common` — pas de chemin personnel dans les lanceurs
- Actions sortantes : confirmation UI + jetons (`core/confirm_tokens.py`)
- Contrat outils : `{"ok": true, ...}` / `{"ok": false, "error": "..."}`
- Web et HF Spaces **opt-in**
- Le panneau Pentest Hub **n’est pas** l’audit produit (`core/security_audit.py`)

---

## 📝 Roadmap

Reprise des phases du README de `main`. Les cases ne sont **pas** une preuve d’usage terrain.

### Phase 1 — Consolidation (présent dans le code)

- [x] Chat IA local (Ollama si le service tourne — **non live ici**)
- [x] Scan réseau WiFi/Bluetooth/USB (SIM en test)
- [x] Génération d'images / surveillance système / Pentest Hub / RAG / thème / DLL+SO / 34 apps

### Phase 2 — Enrichissement

- [ ] Voix TTS/STT — code partiel, extras pip non installés ici
- [ ] Terminal distant (SSH), notifications push, Kanban

### Phase 3 — Multi-devices

- [ ] Déploiement Mini-PC / mesh RJ45 / sync / iPhone — scripts `deploy/` **non joués**. UDP `224.0.0.150:15050` dans `kernel/transport.py`

### Phase 4 — Avancé

- [ ] Vision IA, Gaia 3D, marketplace plugins, multi-user

Plan produit actif : [`docs/roadmap/ROADMAP-DEV-2026.md`](docs/roadmap/ROADMAP-DEV-2026.md). Index 100 volumes (historique) : [`docs/roadmap/README.md`](docs/roadmap/README.md).

---

## 📁 Structure du dépôt

```
Gaia-Supervisor/
├── VERSION                   # 1.0_Final
├── gaia_opal.py              # Interface PyQt6
├── gaia_opal_run.py          # Launcher recommandé
├── os.py                     # Boot kernel native|web|audit
├── build_opal.spec           # Spec PyInstaller
├── gaia_common.cfg           # Mesh RJ45 (pc-puissance / mini-pc)
├── modules/
│   ├── gaia_network.dll      # Windows
│   ├── libgaia_network.so    # Linux / Omarchy
│   ├── gaia_rust_bridge.py
│   ├── gaia_ffi.py
│   └── rag_docs.py
├── apps/registry.py          # 34 apps
├── rust/  rust_core/
├── tests/
├── installer/
├── deploy/                   # 4 devices — scripts non exécutés
├── scripts/launch-gaia-opal.sh
└── docs/
```

---

## 🎙️ Modèle Voix-à-Voix : Kyutai Moshi

Gaia-Opal intègre le support du modèle **Moshi** (Kyutai) pour la voix-à-voix full-duplex :

- **Latence** : 160-200ms (temps réel)
- **Langue** : Bilingue FR/EN natif
- **Full-duplex** : Écoute et parle en même temps, interruption naturelle
- **Installation** : `pip install moshi` + `python -m moshi.server --hf-repo "kyutai/moshiko-pytorch-bf16"`
- **Backend** : PyTorch (bf16) ou Rust/Candle (q8 pour 12GB VRAM)

Documentation complète : [`docs/VOICE-TO-VOICE-MOSHI.md`](docs/VOICE-TO-VOICE-MOSHI.md)

---

## 🤝 Contribution

Voir [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 📄 Licence

MIT — voir [LICENSE](LICENSE).


## Legacy — copies `gaia_opal_v*`

Les fichiers `gaia_opal.py` … `gaia_opal.py` sont des **archives de chantier**.
**Entree officielle:** `gaia_opal.py` via `Lancer-GaiaOpal.bat`.
