# 🚀 PC-Puissance — Gaia-Opal Interface Web

**Device** : PC-Puissance (Windows 11 Pro)  
**IP** : 10.0.0.1  
**Rôle** : Interface Web principale pour piloter Gaia  
**OS** : Windows 11 Pro

---

## 📋 Spécifications

| Ressource | Valeur |
|-----------|--------|
| **CPU** | Intel Ultra II 265K |
| **GPU** | RTX 4070Ti (12 GB VRAM) |
| **RAM** | 32 Go |
| **Stockage** | SSD 1 To |
| **Réseau** | RJ45 (1 Gbps) + WiFi |
| **Rôle** | Interface Web + LLM local |

---

## 🛠️ Software requis

| Logiciel | Version | Usage |
|----------|---------|-------|
| **Python** | 3.11 | Runtime principal |
| **Ollama** | 0.33.3+ | LLM local (Qwen3.8-27B, Qwen2.5-VL-7B) |
| **Git** | Latest | Cloner le projet |
| **Node.js** | 20+ | Pour Tauri (optionnel) |

---

## 🚀 Installation

### 1. Cloner le projet

```powershell
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
```

### 2. Créer le venv

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
```

### 3. Installer les dépendances

```powershell
pip install -r requirements.txt
pip install PyQt6 requests faster-whisper pyttsx3
```

### 4. Installer Ollama

```powershell
# Télécharger depuis https://ollama.ai
# Ou via winget
winget install Ollama.Ollama
```

### 5. Télécharger les modèles Ollama

```powershell
# LLM principal
ollama pull hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M

# Vision
ollama pull hf.co/unsloth/Qwen2.5-VL-7B-Instruct-GGUF:Q4_K_M

# Embeddings (pour RAG local de secours)
ollama pull nomic-embed-text:latest
```

### 6. Configurer les IP

```powershell
# config/gaia.json
{
  "ollama_host": "127.0.0.1:11434",
  "qdrant_url": "http://10.0.0.2:6333",
  "rag_server_url": "http://10.0.0.2:8000",
  "node_ip": "10.0.0.1",
  "peer_ip": "10.0.0.2",
  "gaia_version": "3.0"
}
```

### 7. Lancer Gaia-Opal

```powershell
# Mode standalone (si mini-pc non disponible)
set GAIA_STANDALONE=1
.venv\Scripts\python.exe gaia_opal_run.py

# Mode 2 nœuds (si mini-pc disponible)
set GAIA_STANDALONE=0
.venv\Scripts\python.exe gaia_opal_run.py
```

---

## 🔌 Ports utilisés

| Port | Service | Direction |
|------|---------|-----------|
| 11434 | Ollama | Entrée/Sortie |
| 8080 | Gaia-Opal UI | Entrée |
| 8000 | RAG Server (mini-pc) | Sortie |
| 6333 | Qdrant (mini-pc) | Sortie |

---

## 🔥 Firewall Windows

```powershell
# Autoriser Ollama
New-NetFirewallRule -DisplayName "Gaia-Ollama" -Direction Inbound -LocalPort 11434 -Protocol TCP -Action Allow

# Autoriser Gaia-Opal UI
New-NetFirewallRule -DisplayName "Gaia-UI" -Direction Inbound -LocalPort 8080 -Protocol TCP -Action Allow
```

---

## 📁 Structure locale

```
Gaia-Supervisor/
├── .venv/                  # Virtual env Python
├── config/
│   ├── gaia.json           # Configuration principale
│   └── gaia.minipc.json    # Config mini-pc (référence)
├── modules/
│   ├── vision_engine.py    # Vision locale
│   ├── voice_engine.py     # Voix locale
│   └── vector_store.py     # Client Qdrant
├── registry/
│   └── node_registry.py    # Topologie réseau
├── deploy/
│   └── pc-puissance/       # Ce dossier
├── gaia_opal_run.py        # Launcher principal
└── Lancer-GaiaOpal-Standalone.bat
```

---

## 🔧 Maintenance

```powershell
# Mise à jour
git pull origin main
pip install -r requirements.txt

# Nettoyage cache Ollama
ollama rm <model> && ollama pull <model>

# Logs
Get-Content logs/gaia-opal-*.log -Tail 50 -Wait
```

---

*Préconfiguration générée le 2026-09-06 — Robartalito*
