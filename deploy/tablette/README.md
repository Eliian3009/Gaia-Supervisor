# 📱 Tablette — Gaia-OS (Calendrier, Météo, Nouvelles)

**Device** : Tablette (Omarchy/Arch Linux)  
**IP** : 10.0.0.10  
**Rôle** : Gaia-OS pour afficher le calendrier, les nouvelles, la météo  
**OS** : Omarchy (Arch Linux)

---

## 📋 Spécifications

| Ressource | Valeur |
|-----------|--------|
| **CPU** | ARM/x86 (selon tablette) |
| **GPU** | Intégré |
| **RAM** | 8-16 Go |
| **Stockage** | eMMC/SSD 128-256 Go |
| **Réseau** | WiFi uniquement |
| **Rôle** | Gaia-OS (affichage) |

---

## 🛠️ Software requis

| Logiciel | Version | Usage |
|----------|---------|-------|
| **Omarchy** | Latest | OS principal (Arch Linux) |
| **FastAPI** | 0.115+ | Client RAG |
| **Uvicorn** | 0.32+ | Serveur ASGI |
| **Firefox/Chromium** | Latest | Affichage web |

---

## 🚀 Installation

### 1. Installer Omarchy

```bash
# Omarchy est un installateur Arch Linux
# Télécharger depuis https://omarchy.org
# Ou suivre les instructions du projet
```

### 2. Configurer l'IP fixe (WiFi)

```bash
# Connexion au réseau WiFi
nmcli device wifi list
nmcli device wifi connect "SSID" password "password"

# IP fixe via NetworkManager
nmcli con mod "SSID" ipv4.addresses 10.0.0.10/24
nmcli con mod "SSID" ipv4.gateway 10.0.0.1
nmcli con mod "SSID" ipv4.dns "10.0.0.1 8.8.8.8"
nmcli con mod "SSID" ipv4.method manual
nmcli con up "SSID"
```

### 3. Installer les dépendances Python

```bash
sudo pacman -S python python-pip python-virtualenv
```

### 4. Cloner le projet

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
```

### 5. Créer le venv

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 6. Configurer gaia.json

```json
{
  "ollama_host": "10.0.0.1:11434",
  "qdrant_url": "http://10.0.0.2:6333",
  "rag_server_url": "http://10.0.0.2:8000",
  "node_ip": "10.0.0.10",
  "peer_ip": "10.0.0.2",
  "gaia_version": "3.0",
  "device_profile": "tablet",
  "display_mode": "calendar_weather_news"
}
```

### 7. Lancer Gaia-OS Tablet Mode

```bash
# Lancer l'interface tablette
set GAIA_TABLET_MODE=1
.venv/bin/python gaia_tablet.py
```

---

## 🔌 Ports utilisés

| Port | Service | Direction |
|------|---------|-----------|
| 11434 | Ollama (mini-pc) | Sortie |
| 6333 | Qdrant (mini-pc) | Sortie |
| 8000 | RAG Server (mini-pc) | Sortie |
| 8080 | Gaia-OS UI | Entrée |

---

## 🔥 Firewall Linux

```bash
# Autoriser les sorties vers le réseau local
sudo iptables -A OUTPUT -d 10.0.0.0/24 -j ACCEPT

# Autoriser les sorties internet
sudo iptables -A OUTPUT -d 0.0.0.0/0 -p tcp --dport 443 -j ACCEPT
sudo iptables -A OUTPUT -d 0.0.0.0/0 -p tcp --dport 80 -j ACCEPT

# Bloquer les entrées non autorisées
sudo iptables -A INPUT -p tcp --dport 8080 -j ACCEPT
sudo iptables -A INPUT -j DROP
```

---

## 📁 Structure locale

```
Gaia-Supervisor/
├── .venv/                  # Virtual env Python
├── config/
│   └── gaia.json           # Configuration tablette
├── deploy/
│   └── tablette/           # Ce dossier
├── gaia_tablet.py          # Interface tablette
└── modules/
    ├── calendar.py         # Calendrier
    ├── weather.py          # Météo
    └── news.py             # Nouvelles
```

---

## 🔧 Maintenance

```bash
# Mise à jour
git pull origin main
pip install -r requirements.txt

# Redémarrer Gaia-OS
systemctl restart gaia-tablet

# Logs
journalctl -u gaia-tablet -f
```

---

## 📊 Commandes utiles

```bash
# Tester la connexion au mini-PC
curl http://10.0.0.2:6333/collections
curl http://10.0.0.2:8000/rag/search

# Tester Ollama (mini-PC)
curl http://10.0.0.2:11434/api/tags
```

---

*Préconfiguration générée le 2026-09-06 — Robartalito*
