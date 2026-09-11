# Architecture Multi-nœuds — Gaia-Opal V3

> **Ports, IPs et protocoles à jour :** [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md).  
> Ce document (2026-09-06) mélange schéma visé et matériel non mesuré (RTX, « &lt;1 ms »). Gaia-Opal est **PyQt6**, pas une UI HTTP `:8080`.

**Date :** 2026-09-06  
**Objectif :** Architecture complète avec RAG sur mini-PC (Omarchy)

---

## 🏗️ Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        ARCHITECTURE GAIA-OPAL V3                                 │
│                        Multi-nœuds (Windows + Omarchy)                           │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌─────────────────────────────────┐     RJ45 direct      ┌─────────────────────┐│
│  │     PC-PUISSANCE (10.0.0.1)     │ ◄──────────────────► │  MINI-PC (10.0.0.2) ││
│  │     Windows 11 Pro               │    1 Gbps / <1ms     │  Omarchy (Arch)     ││
│  │     RTX 4070Ti / 32 Go RAM      │                      │  Ryzen9 / 32 Go RAM ││
│  │                                  │                      │                     ││
│  │  ┌────────────────────────────┐  │                      │  ┌─────────────────┐││
│  │  │      Gaia-Opal V2           │  │                      │  │   RAG Server    │││
│  │  │      (Interface principale) │  │                      │  │                 │││
│  │  │                             │  │                      │  │  ┌───────────┐  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  │  Qdrant   │  │││
│  │  │  │   PyQt6 UI            │  │  │                      │  │  │  (vector) │  │││
│  │  │  │   2 modes / 5 skins   │  │  │                      │  │  └───────────┘  │││
│  │  │  └───────────────────────┘  │  │                      │  │  ┌───────────┐  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  │  nomic-   │  │││
│  │  │  │   Agent Loop (O-R-A)  │  │  │                      │  │  │  embed    │  │││
│  │  │  └───────────────────────┘  │  │                      │  │  └───────────┘  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  ┌───────────┐  │││
│  │  │  │   Qwen3.8-27B         │  │  │                      │  │  │ ChromaDB  │  │││
│  │  │  │   (Ollama local)      │  │  │                      │  │  │ (backup)  │  │││
│  │  │  └───────────────────────┘  │  │                      │  │  └───────────┘  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │  ┌───────────┐  │││
│  │  │  │   Vision Engine       │  │  │                      │  │  │ Knowledge │  │││
│  │  │  │   (Qwen2.5-VL-7B)     │  │  │                      │  │  │ Base      │  │││
│  │  │  └───────────────────────┘  │  │                      │  │  └───────────┘  │││
│  │  │  ┌───────────────────────┐  │  │                      │  │                 │││
│  │  │  │   Voice Engine        │  │  │   Requêtes RAG ──────┼──┼──►             │││
│  │  │  │   (Whisper + TTS)     │  │  │   (embedding +      │  │                 │││
│  │  │  └───────────────────────┘  │  │    similarité)      │  │                 │││
│  │  │  ┌───────────────────────┐  │  │                      │  │                 │││
│  │  │  │   Tool Registry       │  │  │   Résultats ────────┼──┄┄┄►             │││
│  │  │  │   (MCP local)         │  │  │   (contexte)        │  │                 │││
│  │  │  └───────────────────────┘  │  │                      │  │                 │││
│  │  └────────────────────────────┘  │                      │  └─────────────────┘││
│  └─────────────────────────────────┘                      └─────────────────────┘││
│                                                                                  ││
│                                                                                  ││
│  ┌─────────────────────────────────┐                      ┌─────────────────────┐│
│  │     TABLETTE (10.0.0.10)        │                      │     NAS (10.0.0.20)  ││
│  │     Omarchy (Arch)              │                      │     (Optionnel)      ││
│  │     (Accès distant)             │                      │     Backup RAG       ││
│  └─────────────────────────────────┘                      └─────────────────────┘│
│                                                                                  ││
└─────────────────────────────────────────────────────────────────────────────────┘│
                                                                                   │
                                    ┌──────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              FLUX DE DONNÉES                                     │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  1. Utilisateur → PC-Puissance (Gaia-Opal UI)                                    │
│     │                                                                            │
│  2. Gaia-Opal → "Besoin de connaissances ?"                                      │
│     │                                                                            │
│  3. Si OUI → Requête embedding → Mini-PC (RAG Server)                            │
│     │                                                                            │
│  4. Mini-PC → Qdrant (similarité cosinus) → Contexte pertinent                   │
│     │                                                                            │
│  5. Mini-PC → Résultat → PC-Puissance                                            │
│     │                                                                            │
│  6. PC-Puissance → Qwen3.8-27B (avec contexte) → Réponse                         │
│     │                                                                            │
│  7. PC-Puissance → Voix/Vision/Action → Utilisateur                              │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Détail par nœud

### PC-Puissance (10.0.0.1) — Windows 11 Pro

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| **OS** | Windows 11 Pro | Système principal |
| **UI** | PyQt6 | Interface utilisateur (2 modes, 5 skins) |
| **LLM** | Qwen3.8-27B (Ollama) | Intelligence principale |
| **Vision** | Qwen2.5-VL-7B | Analyse images |
| **Voix** | Whisper + pyttsx3 | ASR + TTS |
| **Agent** | Boucle O-R-A | Orchestration |
| **Tools** | ToolRegistry + MCP | Actions externes |

### Mini-PC (10.0.0.2) — Omarchy (Arch Linux)

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| **OS** | Omarchy (Arch Linux) | Système léger, optimisé IA |
| **Vector DB** | Qdrant | Stockage embeddings |
| **Embeddings** | nomic-embed-text | Vectorisation |
| **Backup** | ChromaDB | Redondance |
| **Knowledge** | Markdown/HTML | Base de connaissances |
| **API** | FastAPI | Serveur HTTP |

### Tablette/iPhone (10.0.0.10) — Omarchy (optionnel)

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| **OS** | Omarchy (Arch Linux) | Accès distant léger |
| **Rôle** | Client RAG | Consultation uniquement |

---

## 🔄 Flux RAG détaillé

```
┌─────────────────────────────────────────────────────────────────────┐
│                     FLUX RAG COMPLET                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  PC-Puissance (Win11)                  Mini-PC (Omarchy)            │
│  ──────────────────                    ────────────────              │
│                                                                      │
│  1. Question utilisateur                                              │
│     "Qu'est-ce que TRUST=0 ?"                                         │
│         │                                                             │
│         ▼                                                             │
│  2. Besoin de contexte ? → OUI                                        │
│         │                                                             │
│         ▼                                                             │
│  3. Embedding de la question                                          │
│     [0.12, -0.45, 0.78, ...]  (512 dims)                            │
│         │                                                             │
│         ▼                                                             │
│  4. Requête HTTP ──────────────────► 5. Reçoit embedding              │
│     POST /rag/search                      │                           │
│     {query_embedding: [...]}              ▼                           │
│                                      6. Qdrant.search()              │
│                                         similarité cosinus            │
│                                          │                           │
│                                          ▼                           │
│                                      7. Top-K résultats              │
│                                         (K=5, score > 0.7)           │
│                                          │                           │
│                                          ▼                           │
│  8. Reçoit contexte ◄────────────── 9. Retourne contexte             │
│     [{"text": "TRUST=0 est...",       [{text, score, source}]         │
│       "score": 0.89}]                                                 │
│         │                                                             │
│         ▼                                                             │
│  10. Prompt enrichi                                                   │
│      "Contexte : TRUST=0 est..."                                      │
│      "Question : Qu'est-ce que TRUST=0 ?"                             │
│         │                                                             │
│         ▼                                                             │
│  11. Qwen3.8-27B génère la réponse                                    │
│         │                                                             │
│         ▼                                                             │
│  12. Réponse à l'utilisateur                                          │
│      "TRUST=0 est un principe de..."                                  │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📐 Schéma de déploiement physique

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              RÉSEAU LOCAL GAIA                               │
│                              10.0.0.0/24                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│                                                                              │
│    ┌──────────────────────────────┐         ┌──────────────────────────────┐│
│    │     PC-PUISSANCE             │         │     MINI-PC                  ││
│    │     10.0.0.1                 │         │     10.0.0.2                 ││
│    │     Windows 11 Pro            │         │     Omarchy (Arch Linux)     ││
│    │     (Compute + Interface)    │         │     (RAG + Stockage)         ││
│    │                              │         │                              ││
│    │  ┌────────────────────────┐  │         │  ┌────────────────────────┐  ││
│    │  │  Gaia-Opal V2          │  │         │  │  RAG Server            │  ││
│    │  │  ├─ PyQt6 UI           │  │         │  │  ├─ Qdrant (:6333)     │  ││
│    │  │  ├─ Qwen3.8-27B        │  │  RJ45   │  │  ├─ nomic-embed        │  ││
│    │  │  ├─ Vision Engine      │  │◄═══════►│  │  ├─ ChromaDB           │  ││
│    │  │  ├─ Voice Engine       │  │ 1 Gbps  │  │  ├─ FastAPI (:8000)    │  ││
│    │  │  ├─ Agent Loop         │  │  <1ms   │  │  └─ Knowledge Base     │  ││
│    │  │  └─ Tool Registry      │  │         │  │                        │  ││
│    │  └────────────────────────┘  │         │  └────────────────────────┘  ││
│    │                              │         │                              ││
│    │  Ollama (:11434)             │         │  Ollama (:11434)             ││
│    │  Qwen3.8-27B (17 GB)         │         │  nomic-embed (274 MB)        ││
│    │  Qwen2.5-VL-7B (6 GB)        │         │                              ││
│    └──────────────────────────────┘         └──────────────────────────────┘│
│                                                                              │
│                                                                              │
│    ┌──────────────────────────────┐         ┌──────────────────────────────┐│
│    │     TABLETTE/iPhone           │         │     NAS (Optionnel)          ││
│    │     10.0.0.10                 │         │     10.0.0.20                 ││
│    │     Omarchy (Arch Linux)      │         │     Backup RAG               ││
│    │     (Accès distant)           │         │                              ││
│    └──────────────────────────────┘         └──────────────────────────────┘│
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Répartition des ressources

| Ressource | PC-Puissance (10.0.0.1) | Mini-PC (10.0.0.2) |
|-----------|-------------------------|---------------------|
| **OS** | Windows 11 Pro | Omarchy (Arch Linux) |
| **CPU** | Intel Ultra II 265K | Ryzen9 |
| **GPU** | RTX 4070Ti (12 GB) | Intégré |
| **RAM** | 32 Go | 32 Go |
| **Stockage** | SSD 1 To | SSD 500 Go |
| **LLM principal** | Qwen3.8-27B (17 GB) | — |
| **Vision** | Qwen2.5-VL-7B (6 GB) | — |
| **RAG** | — | Qdrant + nomic-embed |
| **Embeddings** | — | nomic-embed (274 MB) |
| **Rôle** | Interface + Inférence | Connaissances + Recherche |

---

## 🔌 API RAG Server (Mini-PC Omarchy)

```python
# FastAPI server sur mini-pc (10.0.0.2:8000)

@app.post("/rag/search")
async def search(query: str, k: int = 5):
    """Recherche sémantique dans Qdrant."""
    embedding = embed_model.encode(query)
    results = qdrant.search(collection="gaia_knowledge", vector=embedding, limit=k)
    return {"results": [{"text": r.payload["text"], "score": r.score} for r in results]}

@app.post("/rag/index")
async def index(doc: Document):
    """Indexer un nouveau document."""
    embedding = embed_model.encode(doc.text)
    qdrant.upsert(collection="gaia_knowledge", points=[{
        "id": doc.id,
        "vector": embedding,
        "payload": {"text": doc.text, "source": doc.source}
    }])
    return {"ok": True}
```

---

## ⚠️ Points d'attention

| Point | Détail |
|-------|--------|
| **Latence RJ45** | < 1ms — négligeable vs LLM (~24s) |
| **Débit** | 1 Gbps — suffisant pour embeddings (512 dims) |
| **Panne mini-pc** | PC-Puissance fonctionne en mode dégradé (sans RAG) |
| **Panne PC-Puissance** | Mini-PC continue de servir (autres clients) |
| **Synchronisation** | Qdrant répliqué si besoin |
| **OS différents** | Windows (PC) ↔ Linux (mini-pc) — communication via HTTP |

---

## 📊 Comparaison des OS

| Caractéristique | Windows 11 (PC-Puissance) | Omarchy (Mini-PC) |
|-----------------|---------------------------|-------------------|
| **Type** | NT Kernel | Linux (Arch) |
| **GPU** | CUDA (RTX 4070Ti) | OpenCL (intégré) |
| **Ollama** | ✅ CUDA | ✅ CPU/GPU léger |
| **Qdrant** | ✅ Docker | ✅ Natif |
| **FastAPI** | ✅ Python | ✅ Python |
| **PyQt6** | ✅ Interface principale | ❌ (pas d'UI lourde) |
| **Rôle** | Interface + Inférence | RAG + Stockage |

---

*Document créé le 2026-09-06 — Robartalito (La Bosse)*
