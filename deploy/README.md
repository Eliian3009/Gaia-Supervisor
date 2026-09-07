# 🚀 Déploiement Gaia-Opal

**4 devices, 1 réseau local, 1 IA centrale 100% offline.**

---

## 📊 Les 4 préconfigurations

| Device | IP | OS | Rôle | Fichier |
|--------|----|----|------|---------|
| **PC-Puissance** | 10.0.0.1 | Windows 11 Pro | Interface Web | [deploy/pc-puissance/](pc-puissance/) |
| **Mini-PC** | 10.0.0.2 | Omarchy (Arch) | IA Centrale | [deploy/mini-pc/](mini-pc/) |
| **Tablette** | 10.0.0.10 | Omarchy (Arch) | Calendrier/Météo | [deploy/tablette/](tablette/) |
| **iPhone** | 10.0.0.11 | iOS 26 | Accès distant | [deploy/iphone/](iphone/) |

---

## 🎯 Ordre de déploiement

```
1. Mini-PC (10.0.0.2)     → IA centrale, la clé de voûte
2. PC-Puissance (10.0.0.1) → Interface web pour l'utiliser
3. Tablette (10.0.0.10)    → Gaia-OS pour le salon
4. iPhone (10.0.0.11)      → Accès distant depuis n'importe où
```

---

## 🚀 Démarrage rapide

### Mini-PC (Omarchy)

```bash
cd deploy/mini-pc
chmod +x deploy.sh
./deploy.sh
docker compose up -d
python rag_server.py
```

### PC-Puissance (Windows)

```bash
cd deploy/pc-puissance
./deploy.sh
set GAIA_STANDALONE=0
.venv\Scripts\python.exe gaia_opal_run.py
```

### Tablette (Omarchy)

```bash
cd deploy/tablette
chmod +x deploy.sh
./deploy.sh
set GAIA_TABLET_MODE=1
.venv/bin/python gaia_tablet.py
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
├── pc-puissance/
│   ├── README.md          # Préconfiguration complète
│   └── deploy.sh          # Script d'installation
├── mini-pc/
│   ├── README.md          # Préconfiguration complète
│   ├── deploy.sh          # Script d'installation
│   ├── docker-compose.yml # Qdrant + RAG Server
│   └── rag_server.py      # Serveur FastAPI
├── tablette/
│   ├── README.md          # Préconfiguration complète
│   └── deploy.sh          # Script d'installation
└── iphone/
    ├── README.md          # Préconfiguration complète
    └── GaiaApp/           # Projet Xcode
```

---

## 🔌 Ports par device

| Device | Port | Service |
|--------|------|---------|
| **PC-Puissance** | 11434 | Ollama |
| **PC-Puissance** | 8080 | Gaia-Opal UI |
| **Mini-PC** | 6333 | Qdrant |
| **Mini-PC** | 8000 | RAG Server |
| **Mini-PC** | 11434 | Ollama (embeddings) |
| **Tablette** | 8080 | Gaia-OS UI |
| **iPhone** | 443 | Gaia App |

---

## 📈 Commits pushés (session complète)

| Commit | Description |
|--------|-------------|
| `52e90dd` | feat: préconfigurations déploiement (4 devices) |

---

*Préconfigurations générées le 2026-09-06 — Robartalito*
