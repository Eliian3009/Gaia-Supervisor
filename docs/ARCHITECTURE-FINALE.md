# Architecture Finale — Gaia-Opal V3 Multi-nœuds

> **Ports / IPs / bus à jour :** [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md).  
> Ce document (2026-09-06) liste encore « Gaia-Opal UI `:8080` » — **faux** : Gaia-Opal est **PyQt6** ; `:8080` = `gaia-rust-core`. NAS / caméra / « 1 Gbps » : **aspirational**.

**Date :** 2026-09-06  
**Objectif :** Architecture complète et finale du réseau Gaia

---

## 🏗️ Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              RÉSEAU LOCAL GAIA                                   │
│                              10.0.0.0/24                                        │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌─────────────────────────────────┐     RJ45 direct      ┌─────────────────────┐│
│  │     PC-PUISSANCE (10.0.0.1)     │ ◄──────────────────► │  MINI-PC (10.0.0.2) ││
│  │     Windows 11 Pro               │    1 Gbps / <1ms     │  Omarchy (Arch)     ││
│  │     RTX 4070Ti / 32 Go RAM      │                      │  Ryzen9 / 32 Go RAM ││
│  │                                  │                      │                     ││
│  │  ┌────────────────────────────┐  │                      │  ┌─────────────────┐││
│  │  │   GAIA INTERFACE WEB        │  │                      │  │   GAIA-OS       │││
│  │  │   (Interface utilisateur)   │  │                      │  │   (Full OS)     │││
│  │  │                             │  │                      │  │                 │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  ┌───────────┐  │││
│  │  │  │   PyQt6 UI            │  │  │                      │  │  │  Qdrant   │  │││
│  │  │  │   2 modes / 5 skins   │  │  │                      │  │  │  (vector) │  │││
│  │  │  └───────────────────────┘  │  │                      │  │  └───────────┘  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  ┌───────────┐  │││
│  │  │  │   Qwen3.8-27B         │  │  │                      │  │  │  nomic-   │  │││
│  │  │  │   (Ollama local)      │  │  │                      │  │  │  embed    │  │││
│  │  │  └───────────────────────┘  │  │                      │  │  └───────────┘  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  ┌───────────┐  │││
│  │  │  │   Vision Engine       │  │  │                      │  │  │ ChromaDB  │  │││
│  │  │  │   (Qwen2.5-VL-7B)     │  │  │                      │  │  │ (backup)  │  │││
│  │  │  └───────────────────────┘  │  │                      │  │  └───────────┘  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  ┌───────────┐  │││
│  │  │  │   Voice Engine        │  │  │                      │  │  │ Knowledge │  │││
│  │  │  │   (Whisper + TTS)     │  │  │                      │  │  │ Base      │  │││
│  │  │  └───────────────────────┘  │  │                      │  │  └───────────┘  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │                 │││
│  │  │  │   Agent Loop (O-R-A)  │  │  │   Requêtes RAG ──────┼──┼──►             │││
│  │  │  └───────────────────────┘  │  │   (embedding +      │  │                 │││
│  │  │  ┌───────────────────────┐  │  │    similarité)      │  │                 │││
│  │  │  │   Tool Registry       │  │  │                      │  │                 │││
│  │  │  └───────────────────────┘  │  │   Résultats ────────┼──┄┄┄►             │││
│  │  └────────────────────────────┘  │   (contexte)        │  │                 │││
│  └─────────────────────────────────┘                      │  └─────────────────┘││
│                                                                                  ││
│  ┌─────────────────────────────────┐                      ┌─────────────────────┐│
│  │     TABLETTE (10.0.0.10)        │                      │     iPhone (10.0.0.11)││
│  │     Omarchy (Arch Linux)        │                      │     iOS 26            ││
│  │                                  │                      │                       ││
│  │  ┌────────────────────────────┐  │                      │  ┌─────────────────┐  ││
│  │  │   GAIA-OS (Full)            │  │                      │  │   GAIA APP      │  ││
│  │  │                             │  │                      │  │   (Accès distant)│  ││
│  │  │  ┌───────────────────────┐  │  │                      │  │                 │  ││
│  │  │  │   Calendrier          │  │  │   WiFi               │  │  ┌───────────┐  │  ││
│  │  │  │   Nouvelles           │  │  │◄────────────────────►│  │  │  Chat IA  │  │  ││
│  │  │  │   Météo               │  │  │                      │  │  └───────────┘  │  ││
│  │  │  │   Autres besoins      │  │  │                      │  │  ┌───────────┐  │  ││
│  │  │  └───────────────────────┘  │  │                      │  │  │  Recherche│  │  ││
│  │  │                             │  │                      │  │  └───────────┘  │  ││
│  │  └────────────────────────────┘  │                      │  │  ┌───────────┐  │  ││
│  └─────────────────────────────────┘                      │  │  │Apprentissage│  │  ││
│                                                            │  │  └───────────┘  │  ││
│                                                            │  └─────────────────┘  ││
│                                                            └───────────────────────┘│
│                                                                                    │
└────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Répartition des rôles

| Device | IP | OS | Rôle | Interface |
|--------|----|----|------|-----------|
| **PC-Puissance** | 10.0.0.1 | Windows 11 Pro | Interface Web Gaia | PyQt6 Desktop |
| **Mini-PC** | 10.0.0.2 | Omarchy (Arch) | IA Centrale (Gaia-OS) | Full OS |
| **Tablette** | 10.0.0.10 | Omarchy (Arch) | Gaia-OS (Calendrier, Météo, Nouvelles) | Full OS |
| **iPhone** | 10.0.0.11 | iOS 26 | Accès distant IA | App Mobile |

---

## 🔌 Ports et services

| Device | Port | Service | Protocole |
|--------|------|---------|-----------|
| **10.0.0.1** | 11434 | Ollama | HTTP |
| **10.0.0.1** | 8080 | Gaia-Opal UI | HTTP |
| **10.0.0.2** | 6333 | Qdrant | HTTP |
| **10.0.0.2** | 8000 | RAG Server (FastAPI) | HTTP |
| **10.0.0.2** | 11434 | Ollama (embeddings) | HTTP |
| **10.0.0.10** | 8080 | Gaia-OS UI | HTTP |
| **10.0.0.11** | 443 | Gaia App | HTTPS |

---

## 🔥 Règles Firewall

### PC-Puissance (10.0.0.1)

**Entrées :**
- 11434 depuis 10.0.0.2 (Ollama)
- 8080 depuis 10.0.0.2, 10.0.0.10-11 (UI)
- 22 depuis 10.0.0.2 (SSH admin)

**Sorties :**
- 6333 vers 10.0.0.2 (Qdrant)
- 8000 vers 10.0.0.2 (RAG)
- 443 vers * (HTTPS internet)

### Mini-PC (10.0.0.2)

**Entrées :**
- 6333 depuis 10.0.0.1, 10.0.0.10-11 (Qdrant)
- 8000 depuis 10.0.0.1, 10.0.0.10-11 (RAG)
- 11434 depuis 10.0.0.1 (Ollama)
- 22 depuis 10.0.0.1 (SSH admin)

**Sorties :**
- 11434 vers 10.0.0.1 (Ollama)
- 443 vers * (HTTPS internet)

### Tablette (10.0.0.10)

**Entrées :**
- 8080 depuis 10.0.0.1, 10.0.0.2 (UI)

**Sorties :**
- 11434 vers 10.0.0.1 (Ollama)
- 6333 vers 10.0.0.2 (Qdrant)
- 8000 vers 10.0.0.2 (RAG)
- 443 vers * (HTTPS internet)

### iPhone (10.0.0.11)

**Entrées :**
- 443 depuis 10.0.0.1, 10.0.0.2 (App)

**Sorties :**
- 11434 vers 10.0.0.1 (Ollama)
- 6333 vers 10.0.0.2 (Qdrant)
- 8000 vers 10.0.0.2 (RAG)
- 443 vers * (HTTPS internet)

---

## 📐 Schéma de déploiement physique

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
│    │     RTX 4070Ti / 32 Go RAM   │         │     Ryzen9 / 32 Go RAM       ││
│    │                              │         │                              ││
│    │  ┌────────────────────────┐  │         │  ┌────────────────────────┐  ││
│    │  │  GAIA INTERFACE WEB     │  │         │  │  GAIA-OS (Full)        │  ││
│    │  │  ├─ PyQt6 UI           │  │         │  │  ├─ Qdrant (:6333)     │  ││
│    │  │  ├─ Qwen3.8-27B        │  │  RJ45   │  │  ├─ nomic-embed        │  ││
│    │  │  ├─ Vision Engine      │  │◄═══════►│  │  ├─ FastAPI (:8000)    │  ││
│    │  │  ├─ Voice Engine       │  │ 1 Gbps  │  │  └─ ChromaDB           │  ││
│    │  │  ├─ Agent Loop         │  │  <1ms   │  │                        │  ││
│    │  │  └─ Tool Registry      │  │         │  │                        │  ││
│    │  └────────────────────────┘  │         │  └────────────────────────┘  ││
│    │                              │         │                              ││
│    │  Ollama (:11434)             │         │  Ollama (:11434)             ││
│    │  Qwen3.8-27B (17 GB)         │         │  nomic-embed (274 MB)        ││
│    └──────────────────────────────┘         └──────────────────────────────┘│
│                                                                              │
│    ┌──────────────────────────────┐         ┌──────────────────────────────┐│
│    │     TABLETTE                  │         │     iPhone                    ││
│    │     10.0.0.10                 │         │     10.0.0.11                 ││
│    │     Omarchy (Arch Linux)      │         │     iOS 26                    ││
│    │                              │         │                              ││
│    │  ┌────────────────────────┐  │         │  ┌────────────────────────┐  ││
│    │  │  GAIA-OS (Full)        │  │         │  │  GAIA APP              │  ││
│    │  │  ├─ Calendrier         │  │  WiFi   │  │  ├─ Chat IA            │  ││
│    │  │  ├─ Nouvelles          │  │◄═══════►│  │  ├─ Recherche          │  ││
│    │  │  ├─ Météo              │  │         │  │  ├─ Apprentissage      │  ││
│    │  │  └─ Autres             │  │         │  │  └─ Utilisations       │  ││
│    │  └────────────────────────┘  │         │  └────────────────────────┘  ││
│    └──────────────────────────────┘         └──────────────────────────────┘│
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Flux de données

```
1. Utilisateur → PC-Puissance (Interface Web)
         │
         ▼
2. Gaia-Opal → "Besoin de connaissances ?"
         │
         ▼
3. Si OUI → Requête embedding → Mini-PC (RAG Server)
         │
         ▼
4. Mini-PC → Qdrant (similarité cosinus) → Contexte pertinent
         │
         ▼
5. Mini-PC → Résultat → PC-Puissance
         │
         ▼
6. PC-Puissance → Qwen3.8-27B (avec contexte) → Réponse
         │
         ▼
7. PC-Puissance → Voix/Vision/Action → Utilisateur
```

---

## 📊 Répartition des ressources

| Ressource | PC-Puissance (10.0.0.1) | Mini-PC (10.0.0.2) | Tablette (10.0.0.10) | iPhone (10.0.0.11) |
|-----------|-------------------------|---------------------|---------------------|---------------------|
| **OS** | Windows 11 Pro | Omarchy (Arch) | Omarchy (Arch) | iOS 26 |
| **CPU** | Intel Ultra II 265K | Ryzen9 | — | — |
| **GPU** | RTX 4070Ti (12 GB) | Intégré | — | — |
| **RAM** | 32 Go | 32 Go | — | — |
| **Stockage** | SSD 1 To | SSD 500 Go | — | — |
| **LLM principal** | Qwen3.8-27B (17 GB) | — | — | — |
| **Vision** | Qwen2.5-VL-7B (6 GB) | — | — | — |
| **RAG** | — | Qdrant + nomic-embed | — | — |
| **Rôle** | Interface Web | IA Centrale | Calendrier/Météo | Accès distant |

---

## ⚠️ Points d'attention

| Point | Détail |
|-------|--------|
| **Latence RJ45** | < 1ms — négligeable vs LLM (~24s) |
| **Débit** | 1 Gbps — suffisant pour embeddings (512 dims) |
| **Panne mini-pc** | PC-Puissance fonctionne en mode dégradé (sans RAG) |
| **Panne PC-Puissance** | Mini-PC continue de servir (tablette/iPhone) |
| **iPhone iOS 26** | Accès distant via HTTPS (sécurisé) |
| **Tablette Omarchy** | Full Gaia-OS (même OS que mini-PC) |

---

*Document créé le 2026-09-06 — Robartalito (La Bosse)*
