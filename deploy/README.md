# 🚀 Déploiement Gaia-Opal

**4 devices, 1 réseau local d’exemple (`10.0.0.0/24`), 1 IA centrale 100% offline.**

> **Statut :** plan et scripts **présents dans le dépôt**. **Aucun** de ces `setup.sh` / `setup.ps1` / `docker compose` n’a été exécuté dans l’audit cloud Linux.  
> **UI réelle :** Gaia-Opal est **PyQt6 natif**, pas un serveur HTTP `:8080` sur le PC-Puissance. Le port **8080** dans le code Rust (`gaia-rust-core`) est le cœur HTTP mesh/RAG. L’API web Python `supervisor.py` est **`127.0.0.1:8001`** et **opt-in** (`GAIA_ALLOW_WEB=1`). Recouper avec le [README racine](../README.md) (section réseau).

---

## 📊 Les 4 préconfigurations

| Device | IP | OS | Rôle | Fichier |
|--------|----|----|------|---------|
| **PC-Puissance** | 10.0.0.1 | Windows 11 Pro | UI **PyQt6** + compute | [deploy/pc-puissance/](pc-puissance/) |
| **Mini-PC** | 10.0.0.2 | Omarchy (Arch) | IA Centrale | [deploy/mini-pc/](mini-pc/) |
| **Tablette** | 10.0.0.10 | Omarchy (Arch) | Calendrier/Météo | [deploy/tablette/](tablette/) |
| **iPhone** | 10.0.0.11 | iOS 26 | Accès distant | [deploy/iphone/](iphone/) |

---

## 🎯 Ordre de déploiement

```
1. Mini-PC (10.0.0.2)     → IA centrale, la clé de voûte
2. PC-Puissance (10.0.0.1) → Gaia-Opal **PyQt6** (pas une UI HTTP :8080)
3. Tablette (10.0.0.10)    → Gaia-OS pour le salon
4. iPhone (10.0.0.11)      → Accès distant depuis n'importe où
```

---

## 🚀 Démarrage rapide

### PC-Puissance (Windows 11) — Configuration automatique depuis GitHub

```powershell
# Exécuter en tant qu'administrateur dans PowerShell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/pc-puissance/setup.ps1" -OutFile "$env:TEMP\setup.ps1"; powershell -ExecutionPolicy Bypass -File "$env:TEMP\setup.ps1"
```

### Mini-PC (Omarchy) — Configuration automatique depuis GitHub

```bash
# Option 1 : Une seule commande
curl -sSL https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/mini-pc/setup.sh | bash

# Option 2 : Cloner puis exécuter
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor/deploy/mini-pc
chmod +x setup.sh
./setup.sh
```

### Tablette (Omarchy) — Configuration automatique depuis GitHub

```bash
# Option 1 : Une seule commande
curl -sSL https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/main/deploy/tablette/setup.sh | bash

# Option 2 : Cloner puis exécuter
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor/deploy/tablette
chmod +x setup.sh
./setup.sh
```

### iPhone (iOS 26)

```bash
cd deploy/iphone
open GaiaApp.xcodeproj
# Build & Run dans Xcode
```

---

## 📁 Structure

```
deploy/
├── README.md                # Ce fichier
├── pc-puissance/
│   ├── README.md            # Préconfiguration complète
│   └── setup.ps1            # ⚡ Configuration automatique (PowerShell)
├── mini-pc/
│   ├── README.md            # Préconfiguration complète
│   ├── setup.sh             # ⚡ Configuration automatique
│   ├── deploy.sh            # Script d'installation manuel
│   ├── gaia-rust.service    # Service systemd (Rust Core)
│   ├── docker-compose.yml   # Qdrant + RAG Server
│   └── rag_server.py        # Serveur FastAPI
├── tablette/
│   ├── README.md            # Préconfiguration complète
│   └── setup.sh             # ⚡ Configuration automatique
├── iphone/
│   ├── README.md            # Préconfiguration complète
│   └── GaiaApp/             # Projet Xcode
└── open-notebook/
    ├── README.md            # Sidecar Documents (UI :8502 / API :5055)
    ├── docker-compose.yml   # SurrealDB + Open Notebook (Ollama hôte)
    └── .env.example         # Secrets locaux — copier vers .env
```

---

## 🔌 Ports par device

| Device | Port d’exemple | Service **dans ces fichiers deploy/** | Réalité code |
|--------|----------------|----------------------------------------|--------------|
| **PC-Puissance** | 11434 | Ollama | Processus externe ; template aussi `127.0.0.1` |
| **PC-Puissance** | 8080 (doc deploy) | « Gaia-Opal UI » | **Ne pas confondre** : UI = PyQt6 ; `:8080` = `gaia-rust-core` si lancé en `--role compute` |
| **Mini-PC** | 6333 | Qdrant | `docker-compose.yml` ; `qdrant_enabled` false par défaut |
| **Mini-PC** | 8000 | RAG Server | `deploy/mini-pc/docker-compose.yml` |
| **PC local** | 8502 / 5055 | Open Notebook UI / API | `deploy/open-notebook/docker-compose.yml` — Ollama hôte |
| **Mini-PC** | 11434 | Ollama embeddings | compose `host.docker.internal` |
| **Mini-PC** | 8080 | Rust Core | `gaia-rust.service`, `--role rag` |
| **Tablette** | 8080 (doc deploy) | « Gaia-OS UI » | Script tablette **non joué** ; UI PyQt6 possible via le même dépôt |
| **iPhone** | 443 | Gaia App | `deploy/iphone/` **non validé** |

---

## 🦀 Rust Core (mini-PC)

Le **Rust Core** est un serveur HTTP haute performance (Axum + CLI clap) qui fournit :
- **Auth JWT** — Bearer token pour les routes protégées
- **WebSocket** — Temps réel pour notifications push
- **Health Monitor** — CPU/RAM/Disk/Network métriques
- **Persistence** — KV Store (Foundation DB)
- **Mesh** — Découverte 4 devices

### Commandes CLI

```bash
# Démarrage basique
gaia-rust-core

# Avec port et rôle
gaia-rust-core --port 8000 --role rag

# Avec config et logs debug
gaia-rust-core --port 8080 --role compute --config gaia.json --log-level debug

# Mode systemd
gaia-rust-core --no-interactive --port 8080
```

### Endpoints HTTP

| Endpoint | Méthode | Auth | Description |
|----------|---------|------|-------------|
| `/health` | GET | ❌ | Santé du service |
| `/mesh/devices` | GET | ❌ | Liste des 4 devices |
| `/mesh/ping` | POST | ❌ | Ping TCP |
| `/vector/search` | POST | ✅ JWT | Recherche RAG |
| `/vector/index` | POST | ✅ JWT | Indexation |
| `/security/token` | POST | ❌ | JWT Auth |
| `/persistence/get` | GET | ✅ JWT | Lecture KV |
| `/persistence/set` | POST | ✅ JWT | Écriture KV |
| `/ws` | WS | ❌ | WebSocket temps réel |

---

## 📱 Gaia-OS Tablette

L'interface tablette affiche :
- **Calendrier** — Événements et rappels
- **Météo** — Prévisions locales
- **Nouvelles** — Actualités
- **Créations** — Galerie des créations IA

### Configuration

```bash
# Vérifier le statut
sudo systemctl status gaia-tablette

# Voir les logs
sudo journalctl -u gaia-tablette -f

# Redémarrer
sudo systemctl restart gaia-tablette
```

---

## 📈 Commits pushés

| Commit | Description |
|--------|-------------|
| `2ebc92c` | deploy: Configuration automatique tablette (Omarchy) |
| `e961969` | deploy: Script setup.sh pour configuration automatique mini-PC |
| `38bfff3` | deploy: Phase B préparée — Binaire Linux + systemd + scripts |
| `52e90dd` | feat: préconfigurations déploiement (4 devices) |
| `63e940e` | feat: Auth middleware + WebSocket + Health Monitor |

---

*Préconfigurations générées le 2026-09-07 — Robartalito*
*Dernière mise à jour : 2026-09-07*
