# 🔄 Plan de Migration vers Rust — Gaia-Opal

**Date :** 2026-09-06  
**Objectif :** Convertir les parties critiques en Rust tout en gardant Python pour l'IA  
**Stratégie :** Coexistence progressive via API REST + FFI

---

## 🧠 Architecture cible : Python ↔ Rust

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         ARCHITECTURE HYBRIDE                                 │
│                         Python ↔ Rust                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        PYTHON (Gardé)                                │    │
│  │                                                                      │    │
│  │  ┌─────────────────────┐  ┌─────────────────────┐                   │    │
│  │  │   LLM (Ollama)      │  │   Vision Engine     │                   │    │
│  │  │   Qwen3.8-27B       │  │   Qwen2.5-VL-7B     │                   │    │
│  │  │   Qwen3:8b          │  │   OCR               │                   │    │
│  │  └─────────────────────┘  └─────────────────────┘                   │    │
│  │                                                                      │    │
│  │  ┌─────────────────────┐  ┌─────────────────────┐                   │    │
│  │  │   Voice Engine      │  │   PyQt6 UI          │                   │    │
│  │  │   Whisper + TTS     │  │   Interface Web     │                   │    │
│  │  └─────────────────────┘  └─────────────────────┘                   │    │
│  │                                                                      │    │
│  │  ┌─────────────────────┐  ┌─────────────────────┐                   │    │
│  │  │   Agent Loop        │  │   Tool Registry     │                   │    │
│  │  │   O-R-A             │  │   MCP               │                   │    │
│  │  └─────────────────────┘  └─────────────────────┘                   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
│                              ↕ API REST / FFI                               │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        RUST (Nouveau)                                │    │
│  │                                                                      │    │
│  │  ┌─────────────────────┐  ┌─────────────────────┐                   │    │
│  │  │   Mesh Engine       │  │   Vector Store      │                   │    │
│  │  │   NATS Client       │  │   Qdrant Client     │                   │    │
│  │  │   RJ45 Direct       │  │   Embeddings Cache  │                   │    │
│  │  └─────────────────────┘  └─────────────────────┘                   │    │
│  │                                                                      │    │
│  │  ┌─────────────────────┐  ┌─────────────────────┐                   │    │
│  │  │   Security Layer    │  │   Foundation DB     │                   │    │
│  │  │   TLS/Encryption    │  │   Persistence       │                   │    │
│  │  │   Auth/AuthZ        │  │   Transactions      │                   │    │
│  │  └─────────────────────┘  └─────────────────────┘                   │    │
│  │                                                                      │    │
│  │  ┌─────────────────────┐  ┌─────────────────────┐                   │    │
│  │  │   Network Utils     │  │   System Monitor    │                   │    │
│  │  │   Ping/TCP/UDP      │  │   CPU/RAM/Disk      │                   │    │
│  │  └─────────────────────┘  └─────────────────────┘                   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Ce qui reste en Python (CRITIQUE)

| Composant | Raison | Impact si Rust |
|-----------|--------|----------------|
| **LLM (Ollama)** | API REST, pas de SDK Rust mature | ❌ Perte de fonctionnalités |
| **Vision Engine** | Qwen2.5-VL-7B via Ollama | ❌ Pas de modèle Rust |
| **Voice Engine** | Whisper + pyttsx3 matures | ❌ Réécriture complexe |
| **PyQt6 UI** | Interface fonctionnelle | ❌ 6+ mois de réécriture |
| **Agent Loop** | Logique métier complexe | ❌ Risque de bugs |
| **Tool Registry** | 32 panneaux PyQt6 | ❌ Tout refaire |

---

## 📊 Ce qui migre vers Rust (OPTIMISATION)

| Composant | Bénéfice Rust | Complexité | Priorité |
|-----------|---------------|------------|----------|
| **Mesh Engine** | Performances réseau | 🟡 Moyenne | 🔴 Haute |
| **Vector Store** | Cache embeddings | 🟢 Faible | 🔴 Haute |
| **Security Layer** | TLS, encryption | 🟡 Moyenne | 🟡 Moyenne |
| **Foundation DB** | Persistence fiable | 🟡 Moyenne | 🟡 Moyenne |
| **Network Utils** | Ping, TCP, UDP | 🟢 Faible | 🟢 Basse |
| **System Monitor** | Métriques système | 🟢 Faible | 🟢 Basse |

---

## 🔄 Stratégie de coexistence

### Option 1 : API REST (recommandé ✅)

```
Python (Flask/FastAPI)  ←→  Rust (Actix/Axum)
     │                           │
     └──── HTTP/JSON ────────────┘
```

**Avantages :**
- Simple à implémenter
- Indépendance totale
- Testable séparément
- Déploiement flexible

**Inconvénients :**
- Latence HTTP (~1ms)
- Sérialisation JSON

### Option 2 : FFI (Performance maximale)

```
Python (ctypes/cffi)  ←→  Rust (C ABI)
     │                           │
     └──── Appel direct ─────────┘
```

**Avantages :**
- Latence minimale (~0.01ms)
- Pas de sérialisation
- Mémoire partagée

**Inconvénients :**
- Complexe à déboguer
- Couplage fort
- Risque de segfault

### Option 3 : IPC (Équilibre)

```
Python  ←→  Rust
     │         │
     └─ Unix ──┘
     Socket /
     Pipes
```

**Avantages :**
- Latence faible (~0.1ms)
- Simple à déboguer
- Standard OS

**Inconvénients :**
- Spécifique à l'OS
- Buffer management

---

## 📅 Plan de migration progressive

### Phase 1 : Fondations (Semaine 1-2)

```
Objectif : Créer le squelette Rust + API REST

Tâches :
├── Créer le projet Rust (Cargo.toml)
├── Implémenter le serveur HTTP (Actix/Axum)
├── Exposer /health, /mesh, /vector, /security
├── Tests unitaires Rust
└── Intégration Python ↔ Rust via HTTP

Livrable :
- rust_core/ (nouveau dossier)
- API REST fonctionnelle
- Tests Python ↔ Rust
```

### Phase 2 : Mesh Engine (Semaine 3-4)

```
Objectif : Remplacer le mesh Python par Rust

Tâches :
├── Implémenter NATS client Rust
├── RJ45 direct (TCP/UDP)
├── Découverte automatique
├── Chiffrement TLS
└── Tests de performance

Livrable :
- mesh_engine.rs
- Comparaison Python vs Rust
- Benchmarks réseau
```

### Phase 3 : Vector Store (Semaine 5-6)

```
Objectif : Cache embeddings en Rust

Tâches :
├── Client Qdrant Rust
├── Cache LRU des embeddings
├── Recherche parallèle
├── Sérialisation bincode
└── Tests de performance

Livrable :
- vector_store.rs
- Cache 10x plus rapide
- Tests unitaires
```

### Phase 4 : Security Layer (Semaine 7-8)

```
Objectif : Sécurité renforcée en Rust

Tâches :
├── TLS 1.3 (rustls)
├── Chiffrement AES-256
├── Auth/AuthZ (JWT)
├── Rate limiting
└── Audit log

Livrable :
- security_layer.rs
- Tests de pénétration
- Conformité TRUST=0
```

### Phase 5 : Foundation DB (Semaine 9-10)

```
Objectif : Persistence fiable en Rust

Tâches :
├── Stockage clé-valeur
├── Transactions ACID
├── Réplication
├── Backup automatique
└── Recovery

Livrable :
- foundation_db.rs
- Tests de charge
- Benchmarks
```

### Phase 6 : Intégration finale (Semaine 11-12)

```
Objectif : Tout assembler

Tâches :
├── Intégration complète
├── Tests bout en bout
├── Documentation
├── Déploiement
└── Migration des données

Livrable :
- Projet hybride complet
- 100% des tests passent
- Documentation mise à jour
```

---

## 📁 Structure du projet hybride

```
Gaia-Supervisor/
├── python/                          # Python (gardé)
│   ├── gaia_opal_run.py             # Launcher principal
│   ├── modules/
│   │   ├── vision_engine.py         # Vision (Python)
│   │   ├── voice_engine.py          # Voix (Python)
│   │   ├── agent_loop.py            # Agent (Python)
│   │   └── tool_registry.py         # Outils (Python)
│   ├── ui/
│   │   └── pyqt6_app.py             # Interface (Python)
│   └── requirements.txt
│
├── rust_core/                       # Rust (nouveau)
│   ├── Cargo.toml
│   ├── src/
│   │   ├── main.rs                  # Serveur HTTP
│   │   ├── mesh/
│   │   │   ├── mod.rs
│   │   │   ├── nats_client.rs       # NATS
│   │   │   ├── tcp_direct.rs        # RJ45
│   │   │   └── discovery.rs         # Découverte
│   │   ├── vector/
│   │   │   ├── mod.rs
│   │   │   ├── qdrant_client.rs     # Qdrant
│   │   │   ├── cache.rs             # LRU Cache
│   │   │   └── embeddings.rs        # Embeddings
│   │   ├── security/
│   │   │   ├── mod.rs
│   │   │   ├── tls.rs               # TLS 1.3
│   │   │   ├── encryption.rs        # AES-256
│   │   │   └── auth.rs              # JWT
│   │   ├── persistence/
│   │   │   ├── mod.rs
│   │   │   ├── foundation_db.rs     # KV Store
│   │   │   ├── transactions.rs      # ACID
│   │   │   └── backup.rs            # Backup
│   │   ├── network/
│   │   │   ├── mod.rs
│   │   │   ├── ping.rs              # Ping
│   │   │   ├── tcp.rs               # TCP
│   │   │   └── udp.rs               # UDP
│   │   └── system/
│   │       ├── mod.rs
│   │       ├── monitor.rs           # Métriques
│   │       └── health.rs            # Santé
│   └── tests/
│       ├── mesh_tests.rs
│       ├── vector_tests.rs
│       ├── security_tests.rs
│       └── integration_tests.rs
│
├── deploy/                          # Déploiement
│   ├── pc-puissance/
│   ├── mini-pc/
│   ├── tablette/
│   └── iphone/
│
├── docs/                            # Documentation
│   ├── ARCHITECTURE-FINALE.md
│   ├── PLAN-MIGRATION-RUST.md       # Ce document
│   └── API.md
│
├── tests/                           # Tests Python (gardés)
│   ├── unit/
│   ├── simulation/
│   ├── mocks/
│   ├── integration/
│   └── performance/
│
└── README.md
```

---

## 🔌 API REST Python ↔ Rust

### Endpoints Rust (pour Python)

| Endpoint | Méthode | Usage |
|----------|---------|-------|
| `/health` | GET | Santé du service |
| `/mesh/ping` | POST | Ping un device |
| `/mesh/discover` | GET | Découvre les devices |
| `/mesh/send` | POST | Envoie un message |
| `/vector/search` | POST | Recherche Qdrant |
| `/vector/index` | POST | Indexe un document |
| `/vector/cache` | GET | Stats du cache |
| `/security/encrypt` | POST | Chiffre des données |
| `/security/decrypt` | POST | Déchiffre des données |
| `/security/token` | POST | Génère un JWT |
| `/persistence/get` | GET | Lit une clé |
| `/persistence/set` | POST | Écrit une clé |
| `/persistence/delete` | DELETE | Supprime une clé |
| `/system/metrics` | GET | Métriques système |

### Exemple d'intégration

```python
# Python appelle Rust via HTTP
import requests

# Mesh : Ping
resp = requests.post("http://localhost:8080/mesh/ping", json={
    "host": "10.0.0.2",
    "port": 8000,
    "count": 5
})
ping_result = resp.json()

# Vector : Recherche
resp = requests.post("http://localhost:8080/vector/search", json={
    "query": "TRUST=0",
    "top_k": 5
})
search_result = resp.json()

# Security : Chiffrement
resp = requests.post("http://localhost:8080/security/encrypt", json={
    "data": "Données sensibles",
    "key": "ma-clé-secrète"
})
encrypted = resp.json()
```

---

## 📊 Comaraison des performances

| Opération | Python | Rust | Gain |
|-----------|--------|------|------|
| **Ping TCP** | ~0.5ms | ~0.05ms | 10x |
| **Recherche Qdrant** | ~5ms | ~0.5ms | 10x |
| **Embedding Cache** | ~2ms | ~0.1ms | 20x |
| **Chiffrement AES** | ~10ms | ~0.5ms | 20x |
| **Écriture KV** | ~3ms | ~0.2ms | 15x |
| **Débit réseau** | ~100 MB/s | ~1 GB/s | 10x |

---

## ⚠️ Risques et mitigations

| Risque | Impact | Mitigation |
|--------|--------|------------|
| Latence HTTP | +1ms | Utiliser Unix sockets |
| Bugs Rust | Crash | Tests exhaustifs |
| FFI segfault | Crash | Préférer API REST |
| Dette technique | Maintenance | Documentation |
| Courbe de productivité | Délai | Formation progressive |

---

## 🎯 Recommandation finale

### ✅ Faire la migration

**Si :**
- Tu veux apprendre Rust
- Tu veux des performances réseau maximales
- Tu as 3-6 mois devant toi
- Tu veux un projet hybride unique

### ❌ Ne pas faire la migration

**Si :**
- Tu veux déployer rapidement
- Le projet actuel suffit
- Tu n'as pas le temps d'apprendre Rust
- Le bottleneck est le LLM (pas le langage)

### 🎯 Ma recommandation

```
Phase 1 : Déployer le projet Python actuel (1-2 mois)
Phase 2 : Ajouter le mesh Rust (mois 3-4)
Phase 3 : Ajouter le vector store Rust (mois 5-6)
Phase 4 : Ajouter la sécurité Rust (mois 7+)
```

---

**Les deux codes peuvent coexister parfaitement via API REST. C'est la approche la plus sûre et la plus flexible.**

---

*Document créé le 2026-09-06 — Robartalito (La Bosse)*
