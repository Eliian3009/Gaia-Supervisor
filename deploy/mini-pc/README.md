# 🖥️ Mini-PC — Gaia-Opal IA Centrale

**Device** : Mini-PC (Omarchy/Arch Linux)  
**IP** : 10.0.0.2  
**Rôle** : IA Centrale (Gaia-OS) + RAG Server + Qdrant  
**OS** : Omarchy (Arch Linux)

---

## 📋 Spécifications

| Ressource | Valeur |
|-----------|--------|
| **CPU** | Ryzen9 |
| **GPU** | Intégré |
| **RAM** | 32 Go |
| **Stockage** | SSD 500 Go |
| **Réseau** | RJ45 (1 Gbps) + WiFi |
| **Rôle** | IA Centrale + RAG + Qdrant |

---

## 🛠️ Software requis

| Logiciel | Version | Usage |
|----------|---------|-------|
| **Omarchy** | Latest | OS principal (Arch Linux) |
| **Ollama** | 0.33.3+ | Embeddings (nomic-embed-text) |
| **Qdrant** | 1.11+ | Base vectorielle RAG |
| **FastAPI** | 0.115+ | Serveur RAG |
| **Uvicorn** | 0.32+ | Serveur ASGI |
| **Docker** | 27+ | Conteneurs (optionnel) |

---

## 🚀 Installation

### 1. Installer Omarchy

```bash
# Omarchy est un installateur Arch Linux
# Télécharger depuis https://omarchy.org
# Ou suivre les instructions du projet
```

### 2. Configurer l'IP fixe

```bash
# /etc/systemd/network/20-wired.network
[Match]
Name=eth0

[Network]
Address=10.0.0.2/24
Gateway=10.0.0.1
DNS=10.0.0.1
DNS=8.8.8.8

# Appliquer
sudo systemctl restart systemd-networkd
```

### 3. Installer Ollama

```bash
# Via le site officiel
curl -fsSL https://ollama.ai/install.sh | sh

# Ou via AUR (Arch)
yay -S ollama
```

### 4. Télécharger les modèles

```bash
# Embeddings (pour RAG)
ollama pull nomic-embed-text:latest

# Optionnel : LLM léger pour tests
ollama pull qwen3:8b
```

### 5. Installer Qdrant

```bash
# Via Docker
docker pull qdrant/qdrant:latest

# Ou via AUR
yay -S qdrant
```

### 6. Déployer le RAG Server

```bash
# Cloner le projet
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor

# Créer le venv
python -m venv .venv
source .venv/bin/activate

# Installer les dépendances
pip install fastapi uvicorn qdrant-client httpx

# Lancer le RAG Server
python -m rag_server
```

### 7. Configurer gaia.json

```json
{
  "ollama_host": "127.0.0.1:11434",
  "qdrant_url": "http://127.0.0.1:6333",
  "rag_server_url": "http://127.0.0.1:8000",
  "node_ip": "10.0.0.2",
  "peer_ip": "10.0.0.1",
  "gaia_version": "3.0",
  "device_profile": "minipc"
}
```

---

## 🔌 Ports utilisés

| Port | Service | Direction |
|------|---------|-----------|
| 11434 | Ollama | Entrée/Sortie |
| 6333 | Qdrant | Entrée |
| 8000 | RAG Server (FastAPI) | Entrée |
| 22 | SSH | Entrée |

---

## 🔥 Firewall Linux (iptables/nftables)

```bash
# Autoriser Qdrant
sudo iptables -A INPUT -p tcp --dport 6333 -s 10.0.0.0/24 -j ACCEPT

# Autoriser RAG Server
sudo iptables -A INPUT -p tcp --dport 8000 -s 10.0.0.0/24 -j ACCEPT

# Autoriser Ollama
sudo iptables -A INPUT -p tcp --dport 11434 -s 10.0.0.0/24 -j ACCEPT

# Bloquer le reste
sudo iptables -A INPUT -s 10.0.0.0/24 -j DROP
```

---

## 📁 Structure locale

```
Gaia-Supervisor/
├── .venv/                  # Virtual env Python
├── config/
│   └── gaia.json           # Configuration mini-pc
├── rag_server/
│   ├── __init__.py
│   ├── main.py             # FastAPI app
│   ├── qdrant_client.py    # Client Qdrant
│   └── embeddings.py       # Ollama embeddings
├── deploy/
│   └── mini-pc/            # Ce dossier
└── docker-compose.yml      # Qdrant + RAG Server
```

---

## 🐳 Docker Compose (optionnel)

```yaml
# docker-compose.yml
version: "3.8"

services:
  qdrant:
    image: qdrant/qdrant:latest
    container_name: gaia-qdrant
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage
    restart: unless-stopped

  rag_server:
    build: ./rag_server
    container_name: gaia-rag
    ports:
      - "8000:8000"
    environment:
      - QDRANT_URL=http://qdrant:6333
      - OLLAMA_URL=http://host.docker.internal:11434
    depends_on:
      - qdrant
    restart: unless-stopped

volumes:
  qdrant_data:
```

---

## 🔧 Maintenance

```bash
# Mise à jour
git pull origin main
pip install -r requirements.txt

# Redémarrer les services
docker compose down && docker compose up -d

# Logs
docker compose logs -f

# Nettoyage Qdrant
curl -X DELETE http://127.0.0.1:6333/collections/gaia_rag
```

---

## 📊 Commandes Qdrant utiles

```bash
# Lister les collections
curl http://127.0.0.1:6333/collections

# Créer la collection RAG
curl -X PUT http://127.0.0.1:6333/collections/gaia_rag \
  -H "Content-Type: application/json" \
  -d '{"vectors": {"size": 768, "distance": "Cosine"}}'

# Rechercher
curl -X POST http://127.0.0.1:6333/collections/gaia_rag/points/search \
  -H "Content-Type: application/json" \
  -d '{"vector": [...], "limit": 5}'
```

---

*Préconfiguration générée le 2026-09-06 — Robartalito*
