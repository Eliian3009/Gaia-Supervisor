# PLAN DE DÉVELOPPEMENT LONG TERME — Gaia-Opal

**Version :** 1.0  
**Date :** 2026-09-06  
**Auteur :** Robartalito (La Bosse)  
**Objectif :** Roadmap complète du projet Gaia-Opal (V1 → V3+)

---

## 🎯 Vision

Gaia-Opal = **compagnon IA local offline** (PyQt6 + Ollama, licence MIT, repo `Eliian3009/Gaia-Supervisor`).

**Mission :** Fournir un assistant IA 100% local, privé, sans dépendance cloud, capable de fonctionner sur un PC standalone (RTX 4070Ti) ou en mesh multi-nœuds.

---

## 📊 État actuel (septembre 2026)

| Composant | Version | Statut |
|-----------|---------|--------|
| Gaia-Opal V1 | v1.0_Final | ✅ Complet (EXE 96.2 Mo, 2 nœuds) |
| Gaia-Opal V2 | v2.0 | 🟡 En cours (standalone PC-only) |
| Tests | 679 tests | ✅ ~280 passed, 15 failed isolés |
| Documentation | docs/ | ✅ Structurée |
| Sécurité | TRUST=0 | 🟡 À auditer (Guye) |

---

## 🗺️ Roadmap

---

### Phase 1 — Fondations (✅ Terminée)

| Livrable | Description | Statut |
|----------|-------------|--------|
| Squelette | Structure core/, modules/, kernel/ | ✅ |
| UI PyQt6 | 2 modes, 5 skins, 32 panneaux | ✅ |
| Build EXE | PyInstaller 6.21, 96.2 Mo | ✅ |
| Docs | FEUILLE-DE-ROUTE, IMPORT-MAP | ✅ |
| NodeRegistry | Topologie 2 nœuds | ✅ |

---

### Phase 2 — V2 Standalone (🟡 En cours)

| Livrable | Description | Échéance |
|----------|-------------|----------|
| NodeRegistry V2 | Mode standalone (1 nœud) | Sept 2026 |
| Launcher V2 | `Lancer-GaiaOpal-Standalone.bat` | Sept 2026 |
| Config Ollama | Qwen3.8-27B local | Sept 2026 |
| Tests V2 | Validation standalone | Oct 2026 |
| Nedles2 | Orchestrateur local | Oct 2026 |

---

### Phase 3 — Intelligence (Oct-Dec 2026)

| Livrable | Description | Priorité |
|----------|-------------|----------|
| **Qwen3.8-27B optimisé** | Quantification, batch, cache | 🔴 Haute |
| **Vision locale** | Qwen2.5-VL-7B (images, OCR) | 🔴 Haute |
| **Voix locale** | ASR (Whisper) + TTS (Piper) | 🟡 Moyenne |
| **Mémoire persistante** | RAG local (Qdrant + nomic-embed) | 🟡 Moyenne |
| **Autonomie** | Agent loop (observer → raisonner → agir) | 🟡 Moyenne |
| **Plugin système** | Chargement dynamique de skills | 🟡 Moyenne |

---

### Phase 4 — Multi-nœuds (Jan-Mar 2027)

| Livrable | Description | Priorité |
|----------|-------------|----------|
| **Mesh RJ45** | Connexion PC ↔ Mini-PC | 🔴 Haute |
| **Offload intelligent** | Délégation tâches lourdes → mini-pc | 🔴 Haute |
| **Synchronisation** | État partagé entre nœuds | 🟡 Moyenne |
| **Haute disponibilité** | Basculement si un nœud tombe | 🟡 Moyenne |
| **Tablette/iPhone** | Accès distant (non-canonique) | 🟢 Basse |

---

### Phase 5 — Écosystème (Avr-Jun 2027)

| Livrable | Description | Priorité |
|----------|-------------|----------|
| **App Store Gaia** | Marketplace de plugins/skills | 🟡 Moyenne |
| **API publique** | REST + WebSocket pour tiers | 🟡 Moyenne |
| **Multi-utilisateurs** | Profils, permissions, isolation | 🟡 Moyenne |
| **Chiffrement E2E** | Secrets, tokens, données sensibles | 🟡 Moyenne |
| **Audit sécurité** | Audit externe TRUST=0 | 🟢 Basse |

---

### Phase 6 — Vision (Jul 2027+)

| Livrable | Description | Priorité |
|----------|-------------|----------|
| **Gaia-OS v2** | Noyau Rust (Tauri 2) | 🟡 Moyenne |
| **Edge computing** | Inférence sur GPU dédié | 🟢 Basse |
| **IoT intégré** | Capteurs, caméras, domotique | 🟢 Basse |
| **Fédération** | Multi-PC, multi-lieux | 🟢 Basse |

---

## 🏗️ Architecture cible

```
┌─────────────────────────────────────────────────────────────┐
│                    Gaia-Opal V3 (2027)                       │
├─────────────────────────────────────────────────────────────┤
│  UI Layer        │ PyQt6 (2 modes, 5 skins, 32 panneaux)    │
├─────────────────────────────────────────────────────────────┤
│  Agent Layer     │ Boucle O-R-A (Observer-Raisonner-Agir)    │
├─────────────────────────────────────────────────────────────┤
│  Skills Layer    │ Plugin système (skills dynamiques)        │
├─────────────────────────────────────────────────────────────┤
│  IA Layer        │ Ollama (Qwen3.8-27B + Vision + Voix)     │
├─────────────────────────────────────────────────────────────┤
│  Memory Layer    │ RAG local (Qdrant + nomic-embed)         │
├─────────────────────────────────────────────────────────────┤
│  Mesh Layer      │ NATS (multi-nœuds RJ45)                  │
├─────────────────────────────────────────────────────────────┤
│  Security Layer  │ TRUST=0 (moindre privilège, E2E, audit)  │
└─────────────────────────────────────────────────────────────┘
```

---

## 📈 Métriques de succès

| Métrique | Objectif V2 | Objectif V3 |
|----------|-------------|-------------|
| **Réponse IA** | < 30s | < 5s |
| **RAM utilisée** | < 24 Go | < 16 Go |
| **Tests passés** | > 90% | > 95% |
| **Uptime** | 99% | 99.9% |
| **Plugins** | 0 | 10+ |
| **Nœuds** | 1 | 2+ |

---

## 👥 Rôles et responsabilités

| Agent | Rôle | Phase actuelle |
|-------|------|----------------|
| 🛡️ **Guye** | Architecture / Sécurité | Phase 2-3 (audit réseau) |
| 🔧 **Louis** | Debug / Diagnostic | Phase 3 (Nedles2) |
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
| Complexité mesh | Moyenne | Moyenne | Reporter à V3 |
| Secrets leak | Élevée | Faible | TRUST=0, audit Guye |

---

## 📅 Calendrier

```
2026
├─ Sept  │ V2 standalone (NodeRegistry, launcher)
├─ Oct   │ Qwen3.8-27B optimisé, Nedles2
├─ Nov   │ Vision locale (Qwen2.5-VL-7B)
├─ Déc   │ Voix locale, mémoire RAG
│
2027
├─ Jan   │ Mesh RJ45 (2 nœuds)
├─ Fév   │ Offload intelligent
├─ Mar   │ Synchronisation, HA
├─ Avr   │ App Store Gaia
├─ Mai   │ API publique
├─ Juin  │ Multi-utilisateurs
├─ Juil+ │ Gaia-OS v2 (Rust/Tauri)
```

---

## 🎯 Critères de passage V2 → V3

- [ ] Qwen3.8-27B fonctionnel en standalone
- [ ] Temps de réponse < 30s
- [ ] Tests V2 > 90% passés
- [ ] Documentation V2 à jour
- [ ] Audit sécurité Guye validé
- [ ] Nedles2 implémenté et testé

---

*Document créé le 2026-09-06 — Robartalito (La Bosse)*  
*Prochaine mise à jour : octobre 2026*
