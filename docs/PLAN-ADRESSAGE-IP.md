# Plan d'adressage IP — Réseau Local Gaia

**Date :** 2026-09-06  
**Réseau :** 10.0.0.0/24  
**Passerelle :** 10.0.0.1 (PC-Puissance, aussi interface principale)

---

## 📊 Tableau d'adressage

| IP | Device | OS | Rôle | Type |
|----|--------|----|------|------|
| **10.0.0.1** | PC-Puissance | Windows 11 Pro | Interface + LLM + Passerelle | 🔴 Fixe |
| **10.0.0.2** | Mini-PC | Omarchy (Arch) | RAG Server (Qdrant + FastAPI) | 🔴 Fixe |
| **10.0.0.3** | NAS (optionnel) | — | Backup RAG | 🟡 Fixe |
| **10.0.0.10** | Tablette | Omarchy (Arch) | Accès distant | 🟢 DHCP réservé |
| **10.0.0.11** | iPhone | Omarchy (Arch) | Accès distant | 🟢 DHCP réservé |
| **10.0.0.20** | Caméra USB | — | Vision temps réel | 🟡 Fixe |
| **10.0.0.50** | Imprimante | — | Optionnel | 🟢 DHCP |
| **10.0.0.100-200** | Appareils temporaires | — | DHCP dynamique | 🟢 DHCP |

---

## 🏗️ Schéma réseau

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              RÉSEAU LOCAL GAIA                               │
│                              10.0.0.0/24                                    │
│                              Masque : 255.255.255.0                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌──────────────────────────────────────────────────────────────────────┐  │
│    │                         10.0.0.0/24                                  │  │
│    │                         254 hôtes max                                │  │
│    │                                                                     │  │
│    │  ┌──────────────────────────────┐         ┌────────────────────────┐│  │
│    │  │     PC-PUISSANCE             │         │     MINI-PC            ││  │
│    │  │     10.0.0.1                 │         │     10.0.0.2           ││  │
│    │  │     Windows 11 Pro            │         │     Omarchy (Arch)     ││  │
│    │  │     RTX 4070Ti / 32 Go RAM   │         │     Ryzen9 / 32 Go RAM ││  │
│    │  │                              │         │                        ││  │
│    │  │  ┌────────────────────────┐  │         │  ┌──────────────────┐  ││  │
│    │  │  │  Gaia-Opal V2          │  │         │  │  RAG Server      │  ││  │
│    │  │  │  ├─ PyQt6 UI           │  │         │  │  ├─ Qdrant       │  ││  │
│    │  │  │  ├─ Qwen3.8-27B        │  │  RJ45   │  │  ├─ nomic-embed  │  ││  │
│    │  │  │  ├─ Vision Engine      │  │◄═══════►│  │  ├─ FastAPI      │  ││  │
│    │  │  │  ├─ Voice Engine       │  │ 1 Gbps  │  │  └─ ChromaDB     │  ││  │
│    │  │  │  ├─ Agent Loop         │  │  <1ms   │  │                  │  ││  │
│    │  │  │  └─ Tool Registry      │  │         │  │                  │  ││  │
│    │  │  └────────────────────────┘  │         │  └──────────────────┘  ││  │
│    │  │                              │         │                        ││  │
│    │  │  Ollama (:11434)             │         │  Ollama (:11434)       ││  │
│    │  │  Qwen3.8-27B (17 GB)         │         │  nomic-embed (274 MB)  ││  │
│    │  └──────────────────────────────┘         └────────────────────────┘│  │
│    │                                                                     │  │
│    │  ┌──────────────────────────────┐         ┌────────────────────────┐│  │
│    │  │     TABLETTE/iPhone           │         │     NAS (Optionnel)    ││  │
│    │  │     10.0.0.10-11              │         │     10.0.0.3           ││  │
│    │  │     Omarchy (Arch Linux)      │         │     Backup RAG         ││  │
│    │  │     (Accès distant)           │         │                        ││  │
│    │  └──────────────────────────────┘         └────────────────────────┘│  │
│    │                                                                     │  │
│    │  ┌──────────────────────────────┐                                   │  │
│    │  │     CAMÉRA USB                │                                   │  │
│    │  │     10.0.0.20                 │                                   │  │
│    │  │     (Vision temps réel)       │                                   │  │
│    │  └──────────────────────────────┘                                   │  │
│    │                                                                     │  │
│    │  ┌──────────────────────────────────────────────────────────────┐   │  │
│    │  │     DHCP DYNAMIQUE : 10.0.0.100 → 10.0.0.200                  │   │  │
│    │  │     (Appareils temporaires, invités)                          │   │  │
│    │  └──────────────────────────────────────────────────────────────┘   │  │
│    │                                                                     │  │
│    └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📋 Configuration par device

### 10.0.0.1 — PC-Puissance (Windows 11 Pro)

```
IP : 10.0.0.1
Masque : 255.255.255.0
Passerelle : 10.0.0.1 (lui-même, ou routeur si présent)
DNS : 10.0.0.1 (local) + 8.8.8.8 (Google, backup)
Hostname : pc-puissance
```

**Configuration Windows :**
```powershell
# PowerShell (admin)
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 10.0.0.1 -PrefixLength 24 -DefaultGateway 10.0.0.1
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 10.0.0.1, 8.8.8.8
```

---

### 10.0.0.2 — Mini-PC (Omarchy/Arch Linux)

```
IP : 10.0.0.2
Masque : 255.255.255.0
Passerelle : 10.0.0.1
DNS : 10.0.0.1 + 8.8.8.8
Hostname : mini-pc
```

**Configuration Omarchy (systemd-networkd) :**
```ini
# /etc/systemd/network/20-wired.network
[Match]
Name=eth0

[Network]
Address=10.0.0.2/24
Gateway=10.0.0.1
DNS=10.0.0.1
DNS=8.8.8.8
```

**Ou avec NetworkManager :**
```bash
nmcli con mod "Wired connection 1" ipv4.addresses 10.0.0.2/24
nmcli con mod "Wired connection 1" ipv4.gateway 10.0.0.1
nmcli con mod "Wired connection 1" ipv4.dns "10.0.0.1 8.8.8.8"
nmcli con mod "Wired connection 1" ipv4.method manual
nmcli con up "Wired connection 1"
```

---

### 10.0.0.3 — NAS (Optionnel)

```
IP : 10.0.0.3
Masque : 255.255.255.0
Passerelle : 10.0.0.1
DNS : 10.0.0.1
Hostname : gaia-nas
```

---

### 10.0.0.10 — Tablette (Omarchy)

```
IP : 10.0.0.10
Masque : 255.255.255.0
Passerelle : 10.0.0.1
DNS : 10.0.0.1
Hostname : gaia-tablet
```

---

### 10.0.0.11 — iPhone (Omarchy)

```
IP : 10.0.0.11
Masque : 255.255.255.0
Passerelle : 10.0.0.1
DNS : 10.0.0.1
Hostname : gaia-iphone
```

---

### 10.0.0.20 — Caméra USB

```
IP : 10.0.0.20
Masque : 255.255.255.0
Passerelle : 10.0.0.1
DNS : 10.0.0.1
Hostname : gaia-cam
```

---

## 🔌 Ports et services

| Device | Port | Service | Protocole |
|--------|------|---------|-----------|
| **10.0.0.1** | 11434 | Ollama | HTTP |
| **10.0.0.1** | 8080 | Gaia-Opal UI | HTTP |
| **10.0.0.1** | 22 | SSH (si activé) | SSH |
| **10.0.0.2** | 6333 | Qdrant | HTTP |
| **10.0.0.2** | 8000 | RAG Server (FastAPI) | HTTP |
| **10.0.0.2** | 11434 | Ollama (embeddings) | HTTP |
| **10.0.0.2** | 22 | SSH | SSH |
| **10.0.0.3** | 8096 | Jellyfin (optionnel) | HTTP |
| **10.0.0.3** | 445 | SMB (backup) | SMB |

---

## 📊 Résumé

| Plage IP | Usage | Type |
|----------|-------|------|
| **10.0.0.1** | PC-Puissance | 🔴 Fixe |
| **10.0.0.2** | Mini-PC | 🔴 Fixe |
| **10.0.0.3** | NAS | 🟡 Fixe (optionnel) |
| **10.0.0.10-11** | Tablette/iPhone | 🟢 DHCP réservé |
| **10.0.0.20** | Caméra | 🟡 Fixe |
| **10.0.0.50** | Imprimante | 🟢 DHCP |
| **10.0.0.100-200** | Appareils temporaires | 🟢 DHCP dynamique |

---

## ⚠️ Points d'attention

| Point | Détail |
|-------|--------|
| **Conflit IP** | Vérifier que chaque IP est unique |
| **DHCP** | Désactiver le DHCP sur le routeur si RJ45 direct |
| **Ping** | Tester `ping 10.0.0.2` depuis 10.0.0.1 |
| **Firewall** | Ouvrir les ports nécessaires (11434, 6333, 8000) |
| **DNS local** | Optionnel : configurer un DNS local (dnsmasq) |

---

## 🧪 Tests de connectivité

```bash
# Depuis PC-Puissance (10.0.0.1)
ping 10.0.0.2        # Mini-PC
ping 10.0.0.3        # NAS
ping 10.0.0.10       # Tablette

# Depuis Mini-PC (10.0.0.2)
ping 10.0.0.1        # PC-Puissance
curl http://10.0.0.1:11434/api/tags  # Ollama PC

# Vérifier les ports
nmap 10.0.0.1 -p 11434,8080
nmap 10.0.0.2 -p 6333,8000,11434
```

---

*Document créé le 2026-09-06 — Robartalito (La Bosse)*
