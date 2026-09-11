# Plan Firewall — Réseau Local Gaia

> **Ports / IPs à jour :** [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md).  
> Les règles ci-dessous (2026-09-06) ouvrent `:8080` comme « Gaia-Opal UI » — **faux** : l’UI est PyQt6 ; `:8080` = `gaia-rust-core`. Ce plan n’a **pas** été appliqué (ufw/netsh) dans l’audit cloud.

**Date :** 2026-09-06  
**Objectif :** Règles de pare-feu avec IP d'entrée/sortie pour chaque device  
**Interfaces :** WiFi + RJ45 + USB

---

## 📊 Tableau récapitulatif

| Device | IP | Interface | Entrées | Sorties |
|--------|----|-----------|---------|---------|
| **PC-Puissance** | 10.0.0.1 | RJ45 + WiFi | 10.0.0.2, 10.0.0.10-11 | 10.0.0.2, 10.0.0.3, 10.0.0.10-11 |
| **Mini-PC** | 10.0.0.2 | RJ45 + WiFi | 10.0.0.1, 10.0.0.10-11 | 10.0.0.1, 10.0.0.3 |
| **Tablette** | 10.0.0.10 | WiFi uniquement | 10.0.0.1, 10.0.0.2 | 10.0.0.1, 10.0.0.2 |
| **iPhone** | 10.0.0.11 | WiFi uniquement | 10.0.0.1, 10.0.0.2 | 10.0.0.1, 10.0.0.2 |
| **NAS** | 10.0.0.3 | RJ45 | 10.0.0.1, 10.0.0.2 | 10.0.0.1, 10.0.0.2 |
| **Caméra USB** | — | USB (pas IP) | PC-Puissance (USB) | — |

---

## 🏗️ Schéma réseau complet

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              RÉSEAU LOCAL GAIA                               │
│                              10.0.0.0/24                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│    ┌──────────────────────────────┐         ┌──────────────────────────────┐│
│    │     PC-PUISSANCE             │         │     MINI-PC                  ││
│    │     10.0.0.1                 │         │     10.0.0.2                 ││
│    │     Windows 11 Pro            │         │     Omarchy (Arch Linux)     ││
│    │                              │         │                              ││
│    │  Interfaces :                │         │  Interfaces :                ││
│    │  ├─ eth0 (RJ45) : 10.0.0.1   │◄═══════►│  ├─ eth0 (RJ45) : 10.0.0.2  ││
│    │  └─ wlan0 (WiFi) : DHCP     │ 1 Gbps  │  └─ wlan0 (WiFi) : DHCP     ││
│    │                              │  <1ms   │                              ││
│    │  ┌────────────────────────┐  │         │  ┌────────────────────────┐  ││
│    │  │  Gaia-Opal V2          │  │         │  │  RAG Server            │  ││
│    │  │  ├─ PyQt6 UI           │  │         │  │  ├─ Qdrant (:6333)     │  ││
│    │  │  ├─ Qwen3.8-27B        │  │         │  │  ├─ nomic-embed        │  ││
│    │  │  ├─ Vision Engine      │  │         │  │  ├─ FastAPI (:8000)    │  ││
│    │  │  ├─ Voice Engine       │  │         │  │  └─ ChromaDB           │  ││
│    │  │  ├─ Agent Loop         │  │         │  │                        │  ││
│    │  │  └─ Tool Registry      │  │         │  │                        │  ││
│    │  └────────────────────────┘  │         │  └────────────────────────┘  ││
│    │                              │         │                              ││
│    │  Ollama (:11434)             │         │  Ollama (:11434)             ││
│    │  Qwen3.8-27B (17 GB)         │         │  nomic-embed (274 MB)        ││
│    │                              │         │                              ││
│    │  ┌──────────┐                │         │                              ││
│    │  │ Caméra USB│ (pas IP)      │         │                              ││
│    │  └──────────┘                │         │                              ││
│    └──────────────────────────────┘         └──────────────────────────────┘│
│                                                                              │
│    ┌──────────────────────────────┐         ┌──────────────────────────────┐│
│    │     TABLETTE                  │         │     NAS (Optionnel)          ││
│    │     10.0.0.10                 │         │     10.0.0.3                 ││
│    │     Omarchy (Arch Linux)      │         │     Backup RAG               ││
│    │                              │         │                              ││
│    │  Interfaces :                │         │  Interfaces :                ││
│    │  └─ wlan0 (WiFi) : 10.0.0.10 │         │  └─ eth0 (RJ45) : 10.0.0.3   ││
│    │                              │         │                              ││
│    └──────────────────────────────┘         └──────────────────────────────┘│
│                                                                              │
│    ┌──────────────────────────────┐                                          │
│    │     iPhone                    │                                          │
│    │     10.0.0.11                 │                                          ││
│    │     Omarchy (Arch Linux)      │                                          ││
│    │                              │                                          ││
│    │  Interfaces :                │                                          ││
│    │  └─ wlan0 (WiFi) : 10.0.0.11 │                                          ││
│    │                              │                                          ││
│    └──────────────────────────────┘                                          ││
│                                                                              │
│    ┌──────────────────────────────────────────────────────────────┐          │
│    │     DHCP DYNAMIQUE : 10.0.0.100 → 10.0.0.200                  │          │
│    │     (Appareils temporaires, invités)                          │          │
│    └──────────────────────────────────────────────────────────────┘          │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔥 Règles Firewall par device

### 10.0.0.1 — PC-Puissance (Windows 11 Pro)

#### Entrées (INBOUND)

| Port | Protocole | Source IP | Interface | Action | Service |
|------|-----------|-----------|-----------|--------|---------|
| 11434 | TCP | 10.0.0.2 | RJ45 | ✅ ALLOW | Ollama (requêtes du mini-pc) |
| 11434 | TCP | 10.0.0.10-11 | WiFi | ✅ ALLOW | Ollama (requêtes tablette/iphone) |
| 8080 | TCP | 10.0.0.2, 10.0.0.10-11 | RJ45 + WiFi | ✅ ALLOW | Gaia-Opal UI |
| 22 | TCP | 10.0.0.2 | RJ45 | ✅ ALLOW | SSH (admin) |
| 3389 | TCP | 10.0.0.2 | RJ45 | ✅ ALLOW | RDP (admin) |
| * | * | * | * | ❌ DENY | Tout le reste |

#### Sorties (OUTBOUND)

| Port | Protocole | Destination IP | Interface | Action | Service |
|------|-----------|----------------|-----------|--------|---------|
| 11434 | TCP | 10.0.0.2 | RJ45 | ✅ ALLOW | Ollama (vers mini-pc) |
| 6333 | TCP | 10.0.0.2 | RJ45 | ✅ ALLOW | Qdrant (RAG search) |
| 8000 | TCP | 10.0.0.2 | RJ45 | ✅ ALLOW | RAG Server (FastAPI) |
| 443 | TCP | * | WiFi | ✅ ALLOW | HTTPS (internet) |
| 80 | TCP | * | WiFi | ✅ ALLOW | HTTP (internet) |
| 53 | UDP | * | WiFi | ✅ ALLOW | DNS |
| * | * | * | RJ45 | ❌ DENY | Tout le reste (internet bloqué) |

**Spécificités PC-Puissance :**
- RJ45 = réseau local uniquement (pas d'internet)
- WiFi = internet + réseau local
- Caméra USB = pas de réseau (direct USB)

---

### 10.0.0.2 — Mini-PC (Omarchy/Arch Linux)

#### Entrées (INBOUND)

| Port | Protocole | Source IP | Interface | Action | Service |
|------|-----------|-----------|-----------|--------|---------|
| 6333 | TCP | 10.0.0.1 | RJ45 | ✅ ALLOW | Qdrant (search) |
| 8000 | TCP | 10.0.0.1 | RJ45 | ✅ ALLOW | RAG Server (FastAPI) |
| 11434 | TCP | 10.0.0.1 | RJ45 | ✅ ALLOW | Ollama (embeddings) |
| 6333 | TCP | 10.0.0.10-11 | WiFi | ✅ ALLOW | Qdrant (tablette/iphone) |
| 8000 | TCP | 10.0.0.10-11 | WiFi | ✅ ALLOW | RAG Server (tablette/iphone) |
| 22 | TCP | 10.0.0.1 | RJ45 | ✅ ALLOW | SSH (admin) |
| * | * | * | * | ❌ DENY | Tout le reste |

#### Sorties (OUTBOUND)

| Port | Protocole | Destination IP | Interface | Action | Service |
|------|-----------|----------------|-----------|--------|---------|
| 11434 | TCP | 10.0.0.1 | RJ45 | ✅ ALLOW | Ollama (vers pc-puissance) |
| 443 | TCP | * | WiFi | ✅ ALLOW | HTTPS (internet) |
| 80 | TCP | * | WiFi | ✅ ALLOW | HTTP (internet) |
| 53 | UDP | * | WiFi | ✅ ALLOW | DNS |
| * | * | * | RJ45 | ❌ DENY | Tout le reste (internet bloqué) |

**Spécificités Mini-PC :**
- RJ45 = réseau local uniquement (pas d'internet)
- WiFi = internet + réseau local
- Pas de caméra USB

---

### 10.0.0.10 — Tablette (Omarchy/Arch Linux)

#### Entrées (INBOUND)

| Port | Protocole | Source IP | Interface | Action | Service |
|------|-----------|-----------|-----------|--------|---------|
| 8080 | TCP | 10.0.0.1, 10.0.0.2 | WiFi | ✅ ALLOW | Gaia-Opal UI |
| * | * | * | * | ❌ DENY | Tout le reste |

#### Sorties (OUTBOUND)

| Port | Protocole | Destination IP | Interface | Action | Service |
|------|-----------|----------------|-----------|--------|---------|
| 11434 | TCP | 10.0.0.1 | WiFi | ✅ ALLOW | Ollama (vers pc-puissance) |
| 6333 | TCP | 10.0.0.2 | WiFi | ✅ ALLOW | Qdrant (vers mini-pc) |
| 8000 | TCP | 10.0.0.2 | WiFi | ✅ ALLOW | RAG Server (vers mini-pc) |
| 443 | TCP | * | WiFi | ✅ ALLOW | HTTPS (internet) |
| 80 | TCP | * | WiFi | ✅ ALLOW | HTTP (internet) |
| 53 | UDP | * | WiFi | ✅ ALLOW | DNS |
| * | * | * | * | ❌ DENY | Tout le reste |

**Spécificités Tablette :**
- WiFi uniquement (pas de RJ45)
- Accès distant aux services Gaia
- Internet via WiFi

---

### 10.0.0.11 — iPhone (Omarchy/Arch Linux)

#### Entrées (INBOUND)

| Port | Protocole | Source IP | Interface | Action | Service |
|------|-----------|-----------|-----------|--------|---------|
| 8080 | TCP | 10.0.0.1, 10.0.0.2 | WiFi | ✅ ALLOW | Gaia-Opal UI |
| * | * | * | * | ❌ DENY | Tout le reste |

#### Sorties (OUTBOUND)

| Port | Protocole | Destination IP | Interface | Action | Service |
|------|-----------|----------------|-----------|--------|---------|
| 11434 | TCP | 10.0.0.1 | WiFi | ✅ ALLOW | Ollama (vers pc-puissance) |
| 6333 | TCP | 10.0.0.2 | WiFi | ✅ ALLOW | Qdrant (vers mini-pc) |
| 8000 | TCP | 10.0.0.2 | WiFi | ✅ ALLOW | RAG Server (vers mini-pc) |
| 443 | TCP | * | WiFi | ✅ ALLOW | HTTPS (internet) |
| 80 | TCP | * | WiFi | ✅ ALLOW | HTTP (internet) |
| 53 | UDP | * | WiFi | ✅ ALLOW | DNS |
| * | * | * | * | ❌ DENY | Tout le reste |

**Spécificités iPhone :**
- WiFi uniquement (pas de RJ45)
- Mêmes règles que tablette
- Internet via WiFi

---

### 10.0.0.3 — NAS (Optionnel)

#### Entrées (INBOUND)

| Port | Protocole | Source IP | Interface | Action | Service |
|------|-----------|-----------|-----------|--------|---------|
| 445 | TCP | 10.0.0.1, 10.0.0.2 | RJ45 | ✅ ALLOW | SMB (backup) |
| 22 | TCP | 10.0.0.1 | RJ45 | ✅ ALLOW | SSH (admin) |
| * | * | * | * | ❌ DENY | Tout le reste |

#### Sorties (OUTBOUND)

| Port | Protocole | Destination IP | Interface | Action | Service |
|------|-----------|----------------|-----------|--------|---------|
| * | * | * | * | ❌ DENY | Tout (NAS = pas de sorties) |

**Spécificités NAS :**
- RJ45 uniquement (pas de WiFi)
- Stockage passif (pas de sorties)
- Backup RAG uniquement

---

### Caméra USB (pas d'IP)

#### Entrées/Sorties

| Type | Source | Destination | Action |
|------|--------|-------------|--------|
| USB | Caméra → PC-Puissance | Gaia-Opal Vision Engine | ✅ ALLOW |
| Réseau | — | — | N/A |

**Spécificités Caméra :**
- Pas d'IP (connexion USB directe)
- Pas de règles firewall réseau
- Accès via `modules/vision_engine.py`

---

## 📊 Matrice de flux

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              MATRICE DE FLUX                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  DE ↓ / VERS →     10.0.0.1    10.0.0.2    10.0.0.10   10.0.0.11   10.0.0.3 │
│  ─────────────────────────────────────────────────────────────────────────── │
│  10.0.0.1 (PC)     —           ✅ RJ45      ✅ WiFi      ✅ WiFi      ✅ RJ45 │
│  10.0.0.2 (Mini)   ✅ RJ45     —           ✅ WiFi      ✅ WiFi      ✅ RJ45 │
│  10.0.0.10 (Tab)   ✅ WiFi     ✅ WiFi      —           ✅ WiFi      ❌      │
│  10.0.0.11 (iPhone)✅ WiFi     ✅ WiFi      ✅ WiFi      —           ❌      │
│  10.0.0.3 (NAS)    ❌          ❌           ❌           ❌           —      │
│                                                                              │
│  ✅ = Flux autorisé    ❌ = Flux bloqué    — = N/A                           │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔌 Tableau des ports

| Port | Service | Device | Interface | Direction |
|------|---------|--------|-----------|-----------|
| 22 | SSH | Tous | RJ45 + WiFi | Entrée |
| 53 | DNS | Tous | WiFi | Sortie |
| 80 | HTTP | Tous | WiFi | Sortie |
| 443 | HTTPS | Tous | WiFi | Sortie |
| 11434 | Ollama | PC + Mini + Tablette + iPhone | RJ45 + WiFi | Entrée/Sortie |
| 6333 | Qdrant | Mini-PC | RJ45 + WiFi | Entrée |
| 8000 | RAG Server | Mini-PC | RJ45 + WiFi | Entrée |
| 8080 | Gaia-Opal UI | PC-Puissance | RJ45 + WiFi | Entrée |
| 445 | SMB | NAS | RJ45 | Entrée |

---

## ⚠️ Points d'attention

| Point | Détail |
|-------|--------|
| **RJ45 = Local uniquement** | Pas d'internet sur RJ45 (sécurité) |
| **WiFi = Internet + Local** | Internet autorisé uniquement via WiFi |
| **Caméra USB** | Pas de règles firewall (USB direct) |
| **Tablette/iPhone** | WiFi uniquement (pas de RJ45) |
| **NAS** = Stockage passif | Pas de sorties réseau |
| **Ollama** | Accessible depuis tous les devices Gaia |
| **Qdrant** | Accessible depuis PC-Puissance + Tablette + iPhone |

---

## 🧪 Tests de connectivité

```bash
# Depuis PC-Puissance (10.0.0.1)
ping 10.0.0.2        # Mini-PC (RJ45)
ping 10.0.0.10       # Tablette (WiFi)
ping 10.0.0.11       # iPhone (WiFi)
curl http://10.0.0.2:6333/collections  # Qdrant
curl http://10.0.0.2:8000/rag/search    # RAG Server

# Depuis Mini-PC (10.0.0.2)
ping 10.0.0.1        # PC-Puissance (RJ45)
curl http://10.0.0.1:11434/api/tags     # Ollama PC

# Depuis Tablette (10.0.0.10)
ping 10.0.0.1        # PC-Puissance (WiFi)
ping 10.0.0.2        # Mini-PC (WiFi)
curl http://10.0.0.1:8080               # Gaia-Opal UI

# Vérifier les ports
nmap 10.0.0.1 -p 11434,8080
nmap 10.0.0.2 -p 6333,8000,11434
```

---

*Document créé le 2026-09-06 — Robartalito (La Bosse)*
