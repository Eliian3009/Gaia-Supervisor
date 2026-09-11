# Plan d'adressage IP — Réseau Local Gaia

> **Source de vérité ports / rôles / fichiers JSON :** [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md).  
> Ce plan est un **exemple** (`10.0.0.0/24`). Il n’a **pas** été appliqué ni pingé dans l’audit cloud.  
> **Dans les JSON du dépôt :** `10.0.0.1` (PC-Puissance), `10.0.0.2` (Mini-PC). Tablette : `tablet_ip` vide.  
> **Aspirationnel ici :** NAS `.3`, caméra `.20`, imprimante `.50`, DHCP `.100–200`, DNS 8.8.8.8, hostnames `gaia-*`.  
> **Faux dans d’anciennes lignes :** UI Gaia-Opal en HTTP `:8080` (c’est `gaia-rust-core`) ; iPhone « sous Omarchy » (c’est iOS).

**Date :** 2026-09-06 (bannière corrigée 2026-09-11)  
**Réseau d’exemple :** 10.0.0.0/24  
**Passerelle d’exemple :** 10.0.0.1 (`gaia_common.cfg` `mesh.gateway`)

---

## 📊 Tableau d'adressage

| IP | Device | OS | Rôle | Type |
|----|--------|----|------|------|
| **10.0.0.1** | PC-Puissance | Windows 11 Pro | Interface + LLM + Passerelle | 🔴 Fixe |
| **10.0.0.2** | Mini-PC | Omarchy (Arch) | RAG Server (Qdrant + FastAPI) | 🔴 Fixe |
| **10.0.0.3** | NAS (optionnel) | — | Backup RAG | 🟡 Fixe |
| **10.0.0.10** | Tablette | Omarchy (Arch) | Accès distant | 🟢 DHCP réservé |
| **10.0.0.11** | iPhone | **iOS** (`deploy/iphone/`) | Accès distant (doc) | 🟢 DHCP réservé **(deploy, pas JSON)** |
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
│    │  │     TABLETTE 10.0.0.10        │         │     NAS (Optionnel)    ││  │
│    │  │     Omarchy (deploy/, pas JSON)│        │     10.0.0.3           ││  │
│    │  │     iPhone 10.0.0.11 iOS      │         │     Backup RAG         ││  │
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

Recouper avec [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md). **Ne pas** prendre `:8080` pour l’UI PyQt6.

| Device | Port | Service **dans le code / templates** | Note |
|--------|------|--------------------------------------|------|
| **10.0.0.1** | 11434 | Ollama | Exemple LAN ; défaut code `127.0.0.1` |
| **10.0.0.1** | 8080 | `gaia-rust-core --role compute` | **Pas** Gaia-Opal UI |
| **10.0.0.1** | 8001 | `supervisor.py` | Opt-in `GAIA_ALLOW_WEB=1`, défaut bind `127.0.0.1` |
| **10.0.0.2** | 6333 | Qdrant | Off dans `DEFAULTS` ; on dans `gaia.minipc.json` |
| **10.0.0.2** | 8000 | RAG compose | `deploy/mini-pc/docker-compose.yml` — non joué |
| **10.0.0.2** | 8080 | `gaia-rust-core --role rag` | Non compilé dans l’audit |
| **nœuds** | 15050 UDP | `kernel/transport.py` multicast `224.0.0.150` | Défaut `GAIA_TRANSPORT_PORT` |
| **JSON Mini-PC** | 8701 | `transport_port` / `peer_port` | Clés JSON ≠ bind UDP |
| **repli observability** | 18991 | `core/observability.py` `peer_port` | Si la clé JSON est absente |
| SSH/SMB/Jellyfin | 22 / 445 / 8096 | — | **Hors** services Gaia du dépôt |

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
