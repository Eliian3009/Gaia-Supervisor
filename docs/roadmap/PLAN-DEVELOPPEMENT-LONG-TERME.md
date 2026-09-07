# ROADMAP COMPLÈTE — Gaia-Opal V1 → V4

**Version :** 2.0  
**Date :** 2026-09-06  
**Auteur :** Robartalito (La Bosse)  
**Objectif :** Plan de développement complet, structuré et actionnable

---

## 🎯 Vision

Gaia-Opal = **compagnon IA local offline** (PyQt6 + Ollama, licence MIT, repo `Eliian3009/Gaia-Supervisor`).

**Mission :** Fournir un assistant IA 100% local, privé, sans dépendance cloud, capable de fonctionner sur un PC standalone (RTX 4070Ti) ou en mesh multi-nœuds.

**Principes directeurs :**
- **TRUST=0** : Aucune donnée ne sort du PC
- **Offline First** : 100% fonctionnel sans internet
- **Simplicité** : 1 EXE, pas 7 services cloud
- **Souveraineté** : L'utilisateur possède tout

---

## 📊 État actuel (septembre 2026)

| Composant | Version | Statut |
|-----------|---------|--------|
| Gaia-Opal V1 | v1.0_Final | ✅ Complet (EXE 96.2 Mo, 2 nœuds) |
| Gaia-Opal V2 | v2.0 | 🟡 En cours (standalone PC-only) |
| Tests | 679 tests | ✅ ~280 passed, 15 failed isolés |
| Documentation | docs/ | ✅ Structurée |
| Sécurité | TRUST=0 | 🟡 À auditer (Guye) |
| Vision | Qwen2.5-VL-7B | ✅ Module créé |
| Voix | — | ❌ À faire |
| Mémoire | — | ❌ À faire |
| MCP | — | ❌ À faire |
| Code Agent | — | ❌ À faire |

---

## 🗺️ Vue d'ensemble des phases

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        ROADMAP GAIA-OPAL 2026-2028                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Phase 1 (✅)     Phase 2 (🟡)    Phase 3 (⏳)    Phase 4 (⏳)              │
│  ───────────      ───────────     ───────────     ───────────               │
│  Fondations       V2 Standalone   Intelligence    Multi-nœuds               │
│  Sept 2026        Sept-Oct 2026   Oct-Dec 2026    Jan-Mar 2027              │
│                                                                             │
│  ├─ Squelette     ├─ NodeRegistry ├─ Vision       ├─ Mesh RJ45             │
│  ├─ UI PyQt6      ├─ Launcher V2 ├─ Voix         ├─ Offload               │
│  ├─ Build EXE     ├─ Qwen3.8-27B ├─ Mémoire RAG  ├─ Synchronisation       │
│  ├─ Docs          ├─ Tests V2    ├─ MCP local    ├─ HA                    │
│  └─ NodeRegistry  └─ Optimisation├─ Code Agent   └─ Tablette/iPhone       │
│                                   └─ Observabilité                         │
│                                                                             │
│  Phase 5 (⏳)     Phase 6 (⏳)                                               │
│  ───────────      ───────────                                               │
│  Écosystème       Vision 2028+                                               │
│  Avr-Jun 2027     Jul 2027+                                                 │
│                                                                             │
│  ├─ App Store     ├─ Gaia-OS v2 (Rust/Tauri)                               │
│  ├─ API publique  ├─ Edge computing                                        │
│  ├─ Multi-user    ├─ IoT intégré                                           │
│  ├─ Chiffrement   ├─ Fédération                                           │
│  └─ Audit externe └─ AGI locale ?                                          │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📅 Phase 1 — Fondations (✅ Terminée — Sept 2026)

### Objectif
Poser les bases techniques et documentaires du projet.

### Livrables

| # | Livrable | Description | Statut | Commit |
|---|----------|-------------|--------|--------|
| 1.1 | Squelette | Structure core/, modules/, kernel/ | ✅ | `d6dbc2a` |
| 1.2 | UI PyQt6 | 2 modes, 5 skins, 32 panneaux | ✅ | — |
| 1.3 | Build EXE | PyInstaller 6.21, 96.2 Mo | ✅ | `b5c1fc8` |
| 1.4 | Docs | FEUILLE-DE-ROUTE, IMPORT-MAP | ✅ | `a5cf576` |
| 1.5 | NodeRegistry | Topologie 2 nœuds | ✅ | `68f1518` |
| 1.6 | Tests | Structure tests/, conftest.py | ✅ | `483034c` |
| 1.7 | Sécurité | TRUST=0, protection réseau | ✅ | `92e80d5` |

### Métriques

| Métrique | Objectif | Réel |
|----------|----------|------|
| Tests passés | > 90% | ~280 passed, 15 failed |
| WiFi protégé | Oui | ✅ |
| EXE fonctionnel | Oui | ✅ |
| Docs complètes | Oui | ✅ |

---

## 🟡 Phase 2 — V2 Standalone (En cours — Sept-Oct 2026)

### Objectif
Adapter Gaia-Opal pour fonctionner en mode standalone (PC-Puissance uniquement, sans mini-pc).

### Livrables

| # | Livrable | Description | Statut | Priorité |
|---|----------|-------------|--------|----------|
| 2.1 | NodeRegistry V2 | Mode standalone (1 nœud) + mode 2 nœuds | ✅ | 🔴 Haute |
| 2.2 | Launcher V2 | `Lancer-GaiaOpal-Standalone.bat` | ✅ | 🔴 Haute |
| 2.3 | Config Ollama | Qwen3.8-27B optimisé | ✅ | 🔴 Haute |
| 2.4 | Tests V2 | Validation standalone | ✅ | 🔴 Haute |
| 2.5 | Optimisation | ctx 16384, batch 256, 35 GPU layers | ✅ | 🟡 Moyenne |
| 2.6 | Documentation | SPEC-V2, TESTS.md, benchmark | ✅ | 🟡 Moyenne |

### Métriques

| Métrique | Objectif | Réel |
|----------|----------|------|
| Temps de réponse | < 30s | ~24s |
| RAM utilisée | < 24 Go | ~17 Go (Qwen3.8-27B) |
| Tests passés | > 90% | ~280 passed |
| Mode standalone | Fonctionnel | ✅ |

### Critères de passage Phase 2 → 3

- [x] Qwen3.8-27B fonctionnel en standalone
- [x] Temps de réponse < 30s
- [x] Tests V2 > 90% passés
- [x] Documentation V2 à jour
- [ ] Audit sécurité Guye validé (bloqué Smart App Control)

---

## ⏳ Phase 3 — Intelligence (Oct-Dec 2026)

### Objectif
Ajouter les capacités d'intelligence avancées : vision, voix, mémoire, MCP, Code Agent, observabilité.

### Livrables

| # | Livrable | Description | Priorité | Échéance |
|---|----------|-------------|----------|----------|
| 3.1 | Vision locale | Qwen2.5-VL-7B (images, OCR) | 🔴 Haute | Oct 2026 |
| 3.2 | Voix locale | ASR (Whisper) + TTS (Piper) | 🔴 Haute | Oct 2026 |
| 3.3 | Mémoire RAG | Qdrant + nomic-embed local | 🔴 Haute | Nov 2026 |
| 3.4 | MCP local | Serveur MCP pour outils Gaia | 🔴 Haute | Nov 2026 |
| 3.5 | Code Agent | Intégration Claude Code / Aider | 🟡 Moyenne | Déc 2026 |
| 3.6 | Observabilité | Dashboard Phoenix-like | 🟡 Moyenne | Déc 2026 |
| 3.7 | Agent Loop | Boucle O-R-A (Observer-Raisonner-Agir) | 🟡 Moyenne | Déc 2026 |

### Détail des livrables

#### 3.1 — Vision locale

```
Objectif : Analyser des images et capturer via caméra USB

Composants :
├── modules/vision_engine.py     # Module principal (✅ créé)
├── API Ollama (base64)          # Input images
├── Caméra USB (UVC HD Camera)   # Capture temps réel
├── OCR                          # Extraction de texte
└── Panneau UI "Vision"          # Interface PyQt6

Technologies :
├── Qwen2.5-VL-7B-Instruct-GGUF  # 6 GB, déjà installé
├── OpenCV (cv2)                 # Capture caméra
└── Pillow (PIL)                 # Traitement images

Métriques :
├── Temps de réponse : < 10s par image
├── Précision OCR : > 90%
└── Support formats : JPG, PNG, BMP, WebP
```

#### 3.2 — Voix locale

```
Objectif : Reconnaissance vocale et synthèse vocale 100% locales

Composants :
├── modules/voice_engine.py      # Module principal
├── ASR (Whisper)                # Speech-to-Text
├── TTS (Piper)                  # Text-to-Speech
├── Microphone                   # Input audio
└── Haut-parleur                 # Output audio

Technologies :
├── faster-whisper               # ASR local (CPU/GPU)
├── piper-tts                    # TTS local (voix FR)
├── sounddevice                  # Capture audio
└── playsound                    # Lecture audio

Métriques :
├── Latence ASR : < 2s
├── Latence TTS : < 3s
├── Précision ASR : > 85%
└── Voix FR naturelle : Oui
```

#### 3.3 — Mémoire RAG

```
Objectif : Mémoire persistante via Retrieval-Augmented Generation

Composants :
├── modules/rag_engine.py        # Module principal
├── Qdrant (local)               # Base vectorielle
├── nomic-embed-text             # Embeddings (274 MB)
├── Indexation automatique       # Fichiers markdown, code, docs
└── Recherche sémantique         # Similarité cosinus

Technologies :
├── qdrant-client                # Client Qdrant
├── sentence-transformers        # Embeddings locaux
└── watchdog                     # Surveillance fichiers

Métriques :
├── Indexation : < 1s par document
├── Recherche : < 500ms
├── Précision : > 85%
└── Stockage : < 500 MB
```

#### 3.4 — MCP local

```
Objectif : Exposer les outils Gaia via Model Context Protocol

Composants :
├── modules/mcp_server.py        # Serveur MCP local
├── Outils Gaia                  # ToolRegistry existant
├── GitHub integration           # git, issues, PR
└── Database integration         # SQLite queries

Technologies :
├── mcp (Python SDK)             # Protocole MCP
├── FastAPI                      # Serveur HTTP
└── ToolRegistry existant        # Outils Gaia

Métriques :
├── Outils exposés : > 10
├── Latence : < 100ms
└── Compatible clients MCP : Oui
```

#### 3.5 — Code Agent

```
Objectif : Agent capable d'écrire, déboguer et générer du code

Composants :
├── modules/code_agent.py        # Module principal
├── Claude Code CLI              # Génération code
├── Aider                        # Alternative open-source
├── Exécution sandboxée          # subprocess sécurisé
└── Panneau UI "Dev"             # Interface PyQt6

Technologies :
├── anthropic SDK                # Claude Code
├── aider                        # CLI open-source
├── subprocess                   # Exécution sécurisée
└── ast                          # Validation syntaxe

Métriques :
├── Génération : < 30s
├── Exécution sécurisée : Oui
└── Langages supportés : Python, JS, Rust, etc.
```

#### 3.6 — Observabilité

```
Objectif : Monitoring et traçabilité des opérations Gaia

Composants :
├── modules/observability.py     # Module principal
├── Dashboard temps réel         # PyQt6 ou web
├── Métriques                    # Latence, succès, erreurs
├── Traces                       # Historique des opérations
└── Alertes                      # Notifications d'erreurs

Technologies :
├── prometheus-client            # Métriques
├── Dashboard PyQt6              # Interface locale
└── logging structuré            # Logs JSON

Métriques :
├── Latence affichage : < 1s
├── Historique : 30 jours
└── Alertes : Temps réel
```

#### 3.7 — Agent Loop

```
Objectif : Boucle autonome Observer → Raisonner → Agir

Composants :
├── modules/agent_loop.py        # Boucle principale
├── Observer                     # État système, fichiers, contexte
├── Raisonner                    # LLM (Qwen3.8-27B)
├── Agir                         # ToolRegistry, plugins
└── Vérifier                     # Validation des résultats

Technologies :
├── schedule                     # Planification
├── threading                    # Exécution parallèle
└── ToolRegistry existant        # Actions

Métriques :
├── Boucle : < 5s par cycle
├── Autonomie : Tâches planifiées
└── Fiabilité : > 95% succès
```

### Métriques Phase 3

| Métrique | Objectif |
|----------|----------|
| Temps de réponse LLM | < 10s |
| Temps de réponse Vision | < 10s |
| Temps de réponse Voix | < 5s |
| Mémoire RAG | < 500ms |
| Outils MCP | > 10 |
| Tests passés | > 95% |

---

## ⏳ Phase 4 — Multi-nœuds (Jan-Mar 2027)

### Objectif
Connecter plusieurs machines (PC-Puissance + Mini-PC) via RJ45 direct.

### Livrables

| # | Livrable | Description | Priorité | Échéance |
|---|----------|-------------|----------|----------|
| 4.1 | Mesh RJ45 | Connexion PC ↔ Mini-PC | 🔴 Haute | Jan 2027 |
| 4.2 | Offload intelligent | Délégation tâches lourdes | 🔴 Haute | Jan 2027 |
| 4.3 | Synchronisation | État partagé entre nœuds | 🟡 Moyenne | Fév 2027 |
| 4.4 | Haute disponibilité | Basculement si nœud tombe | 🟡 Moyenne | Fév 2027 |
| 4.5 | Tablette/iPhone | Accès distant (non-canonique) | 🟢 Basse | Mar 2027 |

### Détail des livrables

#### 4.1 — Mesh RJ45

```
Objectif : Connexion directe PC ↔ Mini-PC via câble RJ45

Composants :
├── leaf_connect.py              # Connexion NATS
├── Configuration IP statique    # 10.0.0.1 ↔ 10.0.0.2
├── Découverte automatique       # Broadcast UDP
└── Chiffrement                  # TLS 1.3

Métriques :
├── Bande passante : 1 Gbps
├── Latence : < 1ms
└── Fiabilité : 99.9%
```

#### 4.2 — Offload intelligent

```
Objectif : Déléguer les tâches lourdes au nœud approprié

Composants :
├── modules/gaia_offload.py      # Module offload
├── Détection charge             # CPU, RAM, VRAM
├── Routage intelligent          # Complexité → nœud
└── Fallback                     # Basculement si nœud down

Métriques :
├── Délégation : < 100ms
├── Économies CPU : > 30%
└── Succès routage : > 95%
```

### Métriques Phase 4

| Métrique | Objectif |
|----------|----------|
| Latence mesh | < 1ms |
| Bande passante | 1 Gbps |
| Offload succès | > 95% |
| Uptime | 99.9% |

---

## ⏳ Phase 5 — Écosystème (Avr-Jun 2027)

### Objectif
Ouvrir Gaia-Opal à un écosystème plus large (plugins, API, multi-utilisateurs).

### Livrables

| # | Livrable | Description | Priorité | Échéance |
|---|----------|-------------|----------|----------|
| 5.1 | App Store Gaia | Marketplace de plugins/skills | 🟡 Moyenne | Avr 2027 |
| 5.2 | API publique | REST + WebSocket pour tiers | 🟡 Moyenne | Avr 2027 |
| 5.3 | Multi-utilisateurs | Profils, permissions | 🟡 Moyenne | Mai 2027 |
| 5.4 | Chiffrement E2E | Secrets, tokens, données | 🟡 Moyenne | Mai 2027 |
| 5.5 | Audit sécurité | Audit externe TRUST=0 | 🟢 Basse | Juin 2027 |

### Métriques Phase 5

| Métrique | Objectif |
|----------|----------|
| Plugins disponibles | > 20 |
| Utilisateurs simultanés | > 5 |
| Uptime | 99.9% |
| Vulnérabilités critiques | 0 |

---

## ⏳ Phase 6 — Vision 2028+ (Jul 2027+)

### Objectif
Évoluer vers Gaia-OS v2 (Rust/Tauri) et intégrer l'IoT.

### Livrables

| # | Livrable | Description | Priorité | Échéance |
|---|----------|-------------|----------|----------|
| 6.1 | Gaia-OS v2 | Noyau Rust (Tauri 2) | 🟡 Moyenne | Jul 2027 |
| 6.2 | Edge computing | Inférence GPU dédié | 🟢 Basse | Sep 2027 |
| 6.3 | IoT intégré | Capteurs, caméras, domotique | 🟢 Basse | Nov 2027 |
| 6.4 | Fédération | Multi-PC, multi-lieux | 🟢 Basse | Jan 2028 |

---

## 🏗️ Architecture cible V4

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Gaia-Opal V4 (2028)                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                        UI Layer (PyQt6)                              │   │
│  │  2 modes │ 5 skins │ 32 panneaux │ Voice │ Vision │ Code Agent     │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      Agent Layer (O-R-A)                             │   │
│  │  Observer → Raisonner → Agir → Vérifier                             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      Skills Layer (MCP)                              │   │
│  │  ToolRegistry │ Plugins │ Code Agent │ GitHub │ Slack │ DB         │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         IA Layer (Ollama)                            │   │
│  │  Qwen3.8-27B │ Qwen2.5-VL-7B │ Whisper │ Piper │ nomic-embed     │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      Memory Layer (RAG)                              │   │
│  │  Qdrant │ ChromaDB │ SQLite │ DuckDB │ Supabase (optionnel)        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                       Mesh Layer (NATS)                              │   │
│  │  RJ45 direct │ Offload │ Sync │ HA │ Tablette/iPhone              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                     Security Layer (TRUST=0)                         │   │
│  │  Moindre privilège │ E2E │ Audit │ Sandbox │ Secrets                │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Tableau récapitulatif des métriques

| Métrique | V1 (actuel) | V2 (2026) | V3 (2027) | V4 (2028) |
|----------|-------------|-----------|-----------|-----------|
| **Réponse LLM** | ~30s | ~24s | < 10s | < 5s |
| **Vision** | ❌ | ✅ | ✅ | ✅ |
| **Voix** | ❌ | ❌ | ✅ | ✅ |
| **Mémoire** | ❌ | ❌ | ✅ | ✅ |
| **Plugins** | 0 | 0 | 10+ | 20+ |
| **Nœuds** | 2 | 1 | 2 | 3+ |
| **Tests passés** | ~280 | ~300 | > 95% | > 98% |
| **Uptime** | 99% | 99% | 99.9% | 99.99% |

---

## 👥 Rôles et responsabilités

| Agent | Rôle | Phases actives |
|-------|------|----------------|
| 🛡️ **Guye** | Architecture / Sécurité | Phase 2-3 (audit réseau) |
| 🔧 **Louis** | Debug / Diagnostic | Phase 3 (Code Agent) |
| 📚 **Annie** | Documentation / Normes | Phase 2-3 (docs V2) |
| 🟠 **Joanne** | UI/UX | Phase 2 (skins V2) |
| 🤖 **Robartalito** | Coordination / Dev | Toutes phases |

---

## ⚠️ Risques et mitigations

| Risque | Impact | Probabilité | Mitigation |
|--------|--------|-------------|------------|
| Qwen3.8-27B trop lent | Élevée | Haute | Modèle plus léger (Qwen3:8B) |
| Smart App Control bloque | Élevée | Moyenne | Désactiver temporairement |
| Manque de temps | Élevée | Haute | Prioriser les features |
| Complexité mesh | Moyenne | Moyenne | Reporter à V4 |
| Secrets leak | Élevée | Faible | TRUST=0, audit Guye |
| Dépendance Ollama | Moyenne | Moyenne | Abstraction backend LLM |

---

## 📅 Calendrier visuel

```
2026
├─ Sept  │ Phase 1 (✅) + Phase 2 (🟡)
│         ├─ V2 standalone (NodeRegistry, launcher)
│         ├─ Qwen3.8-27B optimisé
│         └─ Tests + docs
│
├─ Oct   │ Phase 3 (⏳)
│         ├─ Vision locale (Qwen2.5-VL-7B)
│         ├─ Voix locale (Whisper + Piper)
│         └─ MCP local
│
├─ Nov   │ Phase 3 (⏳)
│         ├─ Mémoire RAG (Qdrant)
│         └─ Agent Loop (O-R-A)
│
├─ Déc   │ Phase 3 (⏳)
│         ├─ Code Agent (Claude Code)
│         └─ Observabilité
│
2027
├─ Jan   │ Phase 4 (⏳)
│         ├─ Mesh RJ45
│         └─ Offload intelligent
│
├─ Fév   │ Phase 4 (⏳)
│         ├─ Synchronisation
│         └─ Haute disponibilité
│
├─ Mar   │ Phase 4 (⏳)
│         └─ Tablette/iPhone
│
├─ Avr   │ Phase 5 (⏳)
│         ├─ App Store Gaia
│         └─ API publique
│
├─ Mai   │ Phase 5 (⏳)
│         ├─ Multi-utilisateurs
│         └─ Chiffrement E2E
│
├─ Juin  │ Phase 5 (⏳)
│         └─ Audit sécurité externe
│
├─ Juil+ │ Phase 6 (⏳)
│         ├─ Gaia-OS v2 (Rust/Tauri)
│         └─ IoT + Fédération
```

---

## 🎯 Critères de passage entre phases

### Phase 2 → 3
- [x] Qwen3.8-27B fonctionnel en standalone
- [x] Temps de réponse < 30s
- [x] Tests V2 > 90% passés
- [ ] Audit sécurité Guye validé

### Phase 3 → 4
- [ ] Vision locale fonctionnelle
- [ ] Voix locale fonctionnelle
- [ ] Mémoire RAG opérationnelle
- [ ] MCP local opérationnel
- [ ] Tests > 95% passés

### Phase 4 → 5
- [ ] Mesh RJ45 opérationnel
- [ ] Offload intelligent fonctionnel
- [ ] HA opérationnelle
- [ ] Uptime > 99.9%

### Phase 5 → 6
- [ ] App Store opérationnel
- [ ] API publique stable
- [ ] Multi-utilisateurs fonctionnel
- [ ] Audit sécurité validé

---

## 📁 Livrables documentaires

| Document | Description | Statut |
|----------|-------------|--------|
| `docs/roadmap/FEUILLE-DE-ROUTE.md` | Bilan MEGA PLAN | ✅ |
| `docs/roadmap/IMPORT-MAP.md` | Cartographie imports | ✅ |
| `docs/roadmap/SPEC-V2-STANDALONE.md` | Spécification V2 | ✅ |
| `docs/roadmap/PLAN-DEVELOPPEMENT-LONG-TERME.md` | Ce document | ✅ |
| `docs/TESTS.md` | Stratégie tests | ✅ |
| `docs/Qwen3.8-27B-BENCHMARK.md` | Benchmark Qwen3.8-27B | ✅ |
| `docs/VISION-LOCALE.md` | Documentation vision | ✅ |

---

*Document créé le 2026-09-06 — Robartalito (La Bosse)*  
*Prochaine mise à jour : octobre 2026 (fin Phase 2)*
