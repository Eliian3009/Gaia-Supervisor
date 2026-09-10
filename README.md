# ▌GAIA-OS / Gaia-Opal — v11.0.0

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](requirements.txt)
[![Rust](https://img.shields.io/badge/rust-1.80+-orange.svg)](rust/Cargo.toml)
[![Statut](https://img.shields.io/badge/statut-actif-green.svg)](#-statut-du-dépôt)

**Gaia-OS** est le noyau local (kernel, services, ToolRegistry). **Gaia-Opal** est l'interface bureau PyQt6 — compagnon **Ga-ia**, **offline-first**, **Trust=0**, interface **100 % française**. Le **Rust Core** est le serveur HTTP haute performance (Axum + CLI clap).

> **Version :** `v11.0.0` · **Entrée UI :** `gaia_opal.py`  
> **Dépôt :** [github.com/Eliian3009/Gaia-Supervisor](https://github.com/Eliian3009/Gaia-Supervisor) *(privé — préparation publication)*  
> **Doc :** [`docs/README.md`](docs/README.md) · **État réel :** [`ETAT-PROJET.md`](ETAT-PROJET.md)

---

## ⏸ Statut du dépôt

| | |
|---|---|
| **Publication publique** | **En attente** — ne pas rendre le dépôt public tant que la validation terrain Windows n'est pas terminée |
| **Branche de référence** | `main` |
| **Cible utilisateur** | Windows 10/11 · Python 3.11 · Ollama local · Rust 1.80+ |
| **Tests** | **190+ tests** (152 Python + 38 Rust) |
| **TODO** | **0** |
| **Fonctionnalités UI** | ✅ 34 apps · 12+ modules · Pentest Hub · RAG · Thème cuivre/noir |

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

## 🎨 Interface Gaia-Opal v11.0.0

### 34 Applications organisées en 9 groupes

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

### 🔐 Pentest Hub — 12 onglets, 50+ boutons automatisés

![Pentest Hub](docs/validation/screenshots/pentest_hub.png)

| Onglet | Fonctionnalités |
|--------|-----------------|
| 🔍 **Scan** | Nmap rapide/complet/UDP, OS detection, vulnérabilités, découverte réseau |
| 💥 **Exploit** | vsftpd backdoor, FTP anonyme, listener Netcat, élévation privilèges |
| 🔓 **Bruteforce** | Hydra FTP/SSH/HTTP, Medusa SSH |
| 🌐 **Web** | Nikto, Dirb, Gobuster, Burp Suite, DVWA, SQLi test, XSS test |
| 📡 **Réseau** | Wireshark, Netcat listen/scan/receive/connect |
| 🔑 **Post-Exploit** | Sysinfo, privesc, dump, latéral, persistance, clean, keylogger, screenshot, Meterpreter |
| 📋 **Rapport** | Générer, JSON, HTML, checklist, template, historique |
| 🕵️ **OSINT** | Whois, DNS, Shodan, theHarvester, Sherlock, HIBP, Censys, Dorks, Wayback, Recon-ng |
| 🚀 **Autopilot** | Séquence automatisée scan → exploit → rapport |
| 🌐 **Cluster** | Multi-nœuds, scan distribué, agrégation résultats |
| 🏆 **CTF** | 6 challenges intégrés avec score |
| 🔊 **Voix** | Commandes vocales prédéfinies + TTS |

### 📚 RAG Documents

![RAG Documents](docs/validation/screenshots/rag.png)

- **Indexation** : PDF, DOCX, TXT, MD, CSV, JSON, LOG
- **Recherche sémantique** : Embeddings Ollama (nomic-embed-text) + Qdrant
- **Chat contextuel** : Réponses basées sur les documents indexés
- **Drag & drop** : Glisser-déposer des fichiers à indexer

### 🎨 Thème Cuivre/Noir

| Cube | Ga-ia Hub |
|------|-----------|
| ![Cube](docs/validation/screenshots/cube.png) | ![Ga-ia](docs/validation/screenshots/gaia_hub.png) |

| Chat | Réseau |
|------|--------|
| ![Chat](docs/validation/screenshots/chat.png) | ![Réseau](docs/validation/screenshots/network.png) |

| Création | Vision |
|----------|--------|
| ![Création](docs/validation/screenshots/creation_hub.png) | ![Vision](docs/validation/screenshots/vision.png) |

| Configuration | Terminal |
|---------------|----------|
| ![Configuration](docs/validation/screenshots/settings.png) | ![Terminal](docs/validation/screenshots/terminal.png) |

---

## 🦀 Rust Core

### DLL/SO natifs

| Plateforme | Fichier | Taille | Fonctionnalités |
|------------|---------|--------|-----------------|
| **Windows** | `modules/gaia_network.dll` | 3.5 MB | Wi-Fi, Bluetooth, USB |
| **Linux** | `modules/libgaia_network.so` | 3.1 MB | Wi-Fi, Bluetooth, USB |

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

---

## 🚀 Lancement

### Interface PyQt6 (Windows)

```bash
cd C:\Users\sangoku\Gaia-Supervisor
.venv\Scripts\python.exe gaia_opal.py
```

### Build EXE (PyInstaller)

```bash
.venv\Scripts\activate
pyinstaller build_opal.spec --noconfirm --clean
# Sortie : dist/Gaia-Opal-v11.0.0/
```

### Prérequis

- Python 3.11+
- Ollama installé et en cours d'exécution (`ollama serve`)
- (Optionnel) ComfyUI pour la génération d'images
- (Optionnel) Rust 1.80+ pour le Rust Core

---

## 📊 Métriques système

Gaia-Opal surveille en temps réel :

- **CPU** : Utilisation processeur
- **RAM** : Mémoire utilisée/disponible
- **GPU** : Utilisation NVIDIA (nvidia-smi)
- **VRAM** : Mémoire vidéo (total, utilisé, libre)
- **Disque** : Espace par partition
- **Réseau** : WiFi, Bluetooth, USB

---

## 🔒 Sécurité (Trust=0)

- Aucun secret en clair dans le code
- Aucune connexion internet non autorisée
- Validation des entrées utilisateur
- Permissions fichiers strictes
- Journalisation des actions
- Audit sécurité intégré (Pentest Hub)

---

## 📝 Roadmap

### Phase 1 — Consolidation ✅
- [x] Chat IA local (13 modèles)
- [x] Scan réseau WiFi/Bluetooth/USB
- [x] Génération d'images (FLUX/SDXL)
- [x] Surveillance système (CPU/RAM/GPU/VRAM)
- [x] Audit sécurité basique
- [x] Pentest Hub (50+ boutons, 12 onglets)
- [x] RAG Documents (PDF/DOCX/TXT/MD)
- [x] Thème cuivre/noir avec glassmorphism
- [x] DLL/SO natifs (Windows + Linux)
- [x] 34 apps UI

### Phase 2 — Enrichissement (Mois 1-2)
- [ ] Voix (TTS + STT local) — partiel
- [ ] Terminal distant (SSH)
- [ ] Notifications push
- [ ] Kanban/Projets

### Phase 3 — Multi-devices (Mois 2-3)
- [ ] Déploiement Mini-PC
- [ ] Mesh RJ45
- [ ] Sync multi-devices
- [ ] Accès iPhone

### Phase 4 — Avancé (Mois 3-6)
- [ ] Vision IA (4070 Ti)
- [ ] Gaia 3D (STL)
- [ ] Marketplace plugins
- [ ] Mode multi-user

---

## 📁 Structure du dépôt

```
Gaia-Supervisor/
├── gaia_opal.py              # Interface PyQt6 (Windows)
├── gaia_opal_run.py          # Launcher recommandé
├── build_opal.spec           # Spec PyInstaller
├── modules/
│   ├── gaia_network.dll      # DLL Windows (Wi-Fi/BT/USB)
│   ├── libgaia_network.so    # SO Linux (Wi-Fi/BT/USB)
│   ├── gaia_rust_bridge.py   # Bridge Rust → Python
│   ├── gaia_ffi.py           # FFI C ABI
│   ├── rag_docs.py           # RAG Documents
│   ├── network_devices.py    # Contrôle réseau
│   └── ...                   # 50+ modules
├── apps/
│   ├── registry.py           # Registre 34 apps
│   ├── base.py               # BaseAppPanel
│   ├── pentest_hub/          # Pentest Hub (12 onglets)
│   ├── rag/                  # RAG Documents
│   └── ...                   # 34 panneaux UI
├── ui/
│   ├── card_styles.py        # Thème cuivre/noir
│   ├── card_qss.py           # QSS glassmorphism
│   └── color_constants.py    # Palette cuivre
├── rust/                     # Rust Core (Axum)
├── skills/
│   └── pentest-lab/          # 10 skills pentest
├── docs/
│   ├── RELEASE.md            # Notes de version v11
│   └── ARCHITECTURE.md       # Documentation
├── scripts/                  # Scripts utilitaires
└── tests/                    # Tests (190+ total)
```

---

## 🤝 Contribution

Les contributions sont les bienvenues ! Voir [CONTRIBUTING.md](CONTRIBUTING.md) pour les guidelines.

---

## 📄 Licence

MIT — voir [LICENSE](LICENSE).

---

*Gaia-Opal v11.0.0 · 34 apps · 12+ modules · Pentest Hub · RAG · 190+ tests · offline-first · Trust=0 · 100% FR*
