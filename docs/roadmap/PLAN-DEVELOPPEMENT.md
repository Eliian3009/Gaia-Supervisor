# 🗺️ PLAN DE DÉVELOPPEMENT GAIA-OPAL

**Date :** Septembre 2026  
**Version :** 1.0_Final  
**Dépôt :** `C:\Users\sangoku\Gaia-Supervisor`  
**Branche :** `main`  

---

## 📊 État actuel

| Métrique | Valeur | Statut |
|----------|--------|--------|
| **Tests** | 484/547 (90.8%) | 🟡 |
| **Commits** | 240 | ✅ |
| **Fichiers UI > 300L** | 5 | 🟡 |
| **TODO** | 0 | ✅ |
| **Ollama** | 0.0.0.0:11434 (13 modèles) | ✅ |
| **Qdrant** | Docker actif | ✅ |
| **Mini-PC** | 10.0.0.2 (non joignable) | ❌ |

---

## 🎯 Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        PLAN DE DÉVELOPPEMENT                               │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  COURTERME          MOYEN TERME           LONG TERME                        │
│  (1-2 semaines)     (1-3 mois)            (3-6 mois)                        │
│                                                                             │
│  ┌──────────┐      ┌──────────┐          ┌──────────┐                       │
│  │ CONSO-   │      │ ENRICHI- │          │ FEATURES │                       │
│  │ LIDATION │ ───► │ SSEMENT  │ ────────►│ AVANCÉES │                       │
│  └──────────┘      └──────────┘          └──────────┘                       │
│       │                 │                     │                              │
│       ▼                 ▼                     ▼                              │
│  • Refactor       • Qdrant RAG         • Gaia 3D                            │
│  • Mesh RJ45      • Multi-LLM          • Unreal Engine                      │
│  • Firewall       • Plugin SDK         • Marketplace                         │
│  • Tests 100%     • Mobile gateway     • Multi-user                          │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🟢 COUR TERME (1-2 semaines)

### Objectif : Consolidation + Mesh RJ45

| Priorité | Tâche | Livrable | Impact |
|----------|-------|----------|--------|
| **P0** | **Refactor status_column.py** (351L → < 300L) | Extraction des `_apply_*` methods | Haute |
| **P0** | **Firewall Ollama** (port 11434) | Accès distant activé | Haute |
| **P0** | **Vérification RJ45** (câble, switch, alimentation) | Mini-PC joignable | Haute |
| **P1** | **Tests 100%** (484 → 547) | Tous les tests passent | Haute |
| **P1** | **Documentation API** | Swagger/OpenAPI pour Rust Core | Moyenne |
| **P2** | **Optimisation mémoire** | Réduction empreinte RAM | Moyenne |

### Détail des tâches

#### P0 — Refactor status_column.py (351L → < 300L)

```
Fichier : ui/status_column.py (351 lignes)
Objectif : < 300 lignes

Plan :
1. Extraire les _apply_* methods → StatusColumnHandlers (déjà fait partiellement)
2. Extraire les _format_* methods → status_collectors.py (déjà fait)
3. Extraire la construction UI → _build_ui() séparé
4. Résultat attendu : ~280 lignes
```

#### P0 — Firewall Ollama

```
Problème : Port 11434 bloqué (accès distant impossible)
Solution : Règle firewall admin

Commande (en admin) :
  netsh advfirewall firewall add rule name="Ollama" 
    dir=in action=allow protocol=TCP localport=11434

Impact : Accès Ollama depuis iPhone/Mini-PC/Tablette
```

#### P0 — Vérification RJ45

```
Problème : Mini-PC 10.0.0.2 ne répond pas au ping

Checklist :
☐ Câble RJ45 branché (PC ↔ Mini-PC)
☐ Switch/Direct link actif
☐ Mini-PC alimenté
☐ IP configurée (10.0.0.2/24)
☐ Ping depuis PC (10.0.0.1 → 10.0.0.2)

Résultat attendu : Mini-PC joignable, mesh actif
```

#### P1 — Tests 100%

```
Actuel : 484/547 (90.8%)
Objectif : 547/547 (100%)

Échecs à corriger :
- test_v140_plugin_loader_e2e (5 tests) → Config plugin
- test_v157_security_audit (5 tests) → Outils d'audit
- test_v145_observability (1 test) → Bug dans le test
- test_surface_stack (2 tests) → Dépendances
- Divers (37 tests) → Environnement
```

---

## 🟡 MOYEN TERME (1-3 mois)

### Objectif : Enrichissement + Scalabilité

| Priorité | Tâche | Volume | Impact |
|----------|-------|--------|--------|
| **P0** | **Qdrant RAG local** | V120 | Recherche vectorielle |
| **P0** | **Multi-LLM orchestrator** | V201 | Routage intelligent |
| **P0** | **Mesh distribué** | V145 | 4 devices connectés |
| **P1** | **Plugin SDK** | V144 | Chargement dynamique |
| **P1** | **Mobile gateway** | V149 | Accès iPhone |
| **P1** | **Backup automatique** | V146 | Sauvegarde quotidienne |
| **P2** | **Audit de sécurité** | V157 | 0 vulnérabilité |
| **P2** | **WebSocket temps réel** | V145 | Chat bidirectionnel |
| **P2** | **Prometheus + Grafana** | V145 | Monitoring avancé |

### Détail des tâches

#### P0 — Qdrant RAG local (V120)

```
Objectif : Recherche vectorielle locale pour la mémoire Gaia

Livrables :
1. Collection "gaia_memory" (embeddings nomic-embed-text)
2. API REST : /rag/search, /rag/ingest, /rag/delete
3. Intégration avec Ollama (embeddings locaux)
4. Interface UI : panneau "Mémoire sémantique"

Stack :
- Qdrant (Docker, port 6333)
- nomic-embed-text (Ollama, 137M dims)
- Python : qdrant-client 1.19.0

Métriques :
- Latence : < 100ms par recherche
- Précision : > 85% de pertinence
- Stockage : < 500Mo pour 10K documents
```

#### P0 — Multi-LLM orchestrator (V201)

```
Objectif : Routage intelligent entre modèles Ollama

Livrables :
1. Routeur NL → modèle optimal
2. Fallback automatique (modèle indisponible)
3. Load balancing (multi-GPU)
4. Interface UI : sélecteur de modèle intelligent

Logique de routage :
- Question simple → qwen3:4b (rapide)
- Question complexe → qwen3.8-27b-gaia (précis)
- Vision → qwen2.5-vl-7b
- Embedding → nomic-embed-text

Métriques :
- Latence : < 50ms pour le routage
- Précision : > 90% de bon choix
```

#### P0 — Mesh distribué (V145)

```
Objectif : 4 devices connectés (PC + Mini-PC + Tablette + iPhone)

Topology :
  PC-Puissance (10.0.0.1) ←→ Mini-PC (10.0.0.2)
         ↕                           ↕
  Tablette (10.0.0.10)         iPhone (10.0.0.11)

Protocoles :
- RJ45 : PC ↔ Mini-PC (1 Gbps, < 1ms)
- WiFi : Tablette ↔ PC (5 GHz, < 5ms)
- VPN : iPhone ← Internet → PC (WireGuard)

Livrables :
1. Découverte automatique (mDNS)
2. Synchronisation d'état (CRDT)
3. Failover automatique
4. Interface UI : carte du mesh

Métriques :
- Latence inter-nœuds : < 5ms (LAN)
- Synchronisation : < 1s
- Disponibilité : 99.9%
```

#### P1 — Plugin SDK (V144)

```
Objectif : Chargement dynamique de plugins tiers

Livrables :
1. API Plugin (Python class)
2. Sandbox d'exécution (subprocess isolé)
3. Marketplace local (dépôt de plugins)
4. Interface UI : gestionnaire de plugins

Contrat Plugin :
class GaiaPlugin:
    name: str
    version: str
    description: str
    
    def on_load(self, api: PluginApi) -> None: ...
    def on_unload(self) -> None: ...
    def get_panels(self) -> list[Panel]: ...
    def get_tools(self) -> list[Tool]: ...

Sécurité (TRUST=0) :
- Sandbox subprocess (pas d'accès direct)
- Permissions explicites (filesystem, réseau, UI)
- Signature obligatoire (GPG)
```

#### P1 — Mobile gateway (V149)

```
Objectif : Accès iPhone à Gaia-Opal

Livrables :
1. PWA (Progressive Web App)
2. API REST sécurisée (JWT)
3. Push notifications (Web Push)
4. Interface mobile-first

Fonctionnalités :
- Chat avec IA (Qwen3.8-27B)
- Consultation état système
- Notifications (alertes, mises à jour)
- Commandes vocales (Siri Shortcuts)

Stack :
- Frontend : React + PWA
- Backend : Rust (Axum) + JWT
- Push : Web Push Protocol
```

---

## 🔴 LONG TERME (3-6 mois)

### Objectif : Features Avancées + Écosystème

| Priorité | Tâche | Volume | Impact |
|----------|-------|--------|--------|
| **P0** | **Gaia 3D** | V114 | Génération STL |
| **P0** | **Unreal Engine** | V159 | Pilotage UE5 |
| **P1** | **OAuth QR** | V122 | Auth Google/Microsoft |
| **P1** | **Marketplace** | V171 | Plugins tiers |
| **P2** | **Mode multi-user** | V176 | Comptes multiples |
| **P2** | **i18n complète** | V158 | 10 langues |
| **P2** | **GDPR compliance** | V185 | Conformité EU |

### Détail des tâches

#### P0 — Gaia 3D (V114)

```
Objectif : Génération de modèles 3D depuis texte

Livrables :
1. Pipeline texte → STL
2. Aperçu 3D (Three.js / PyQt6)
3. Export STL/OBJ/GLTF
4. Interface UI : panneau "Création 3D"

Stack :
- LLM : Qwen3.8-27B (génération spec)
- 3D : CadQuery (Python) → STL
- Aperçu : trimesh + matplotlib
- Export : STL binaire (impression 3D)

Workflow :
1. Utilisateur décrit l'objet (NL)
2. LLM génère spec JSON (dimensions, formes)
3. CadQuery construit le modèle 3D
4. Aperçu PNG (rendu trimesh)
5. Export STL (impression 3D)

Métriques :
- Temps de génération : < 30s
- Précision dimensionnelle : ± 1mm
- Compatibilité : toutes imprimantes FDM
```

#### P0 — Unreal Engine (V159)

```
Objectif : Pilotage UE5 depuis Gaia-Opal

Livrables :
1. Plugin UE5 (Python/Blueprint)
2. WebSocket bridge (Gaia ↔ UE5)
3. Commandes NL → Actions UE5
4. Interface UI : panneau "Studio 3D"

Fonctionnalités :
- Création d'objets (NL → StaticMesh)
- Modification de matériaux
- Animation de personnages
- Rendu en temps réel

Stack :
- UE5.4+ (Python plugin)
- WebSocket (bridge)
- LLM : Qwen3.8-27B (commandes NL)
- MediaMTX (streaming vidéo)

Workflow :
1. Utilisateur décrit la scène (NL)
2. LLM génère commandes UE5
3. WebSocket → UE5 exécute
4. Retour vidéo (streaming)

Métriques :
- Latence : < 100ms (commande → action)
- Résolution : 1080p60 (streaming)
- Compatibilité : UE5.4+
```

#### P1 — OAuth QR (V122)

```
Objectif : Auth Google/Microsoft via QR code

Livrables :
1. OAuth 2.0 + PKCE flow
2. QR code affiché à l'écran
3. App mobile scanne → auth
4. Stockage sécuré (DPAPI Windows)

Providers :
- Google (Gmail, Calendar, Drive)
- Microsoft (Outlook, OneDrive, Teams)
- GitHub (repos, gists)

Sécurité (TRUST=0) :
- Pas de secrets en clair
- Stockage DPAPI (Windows)
- Refresh tokens automatiques
- Revocation possible
```

#### P1 — Marketplace (V171)

```
Objectif : Écosystème de plugins tiers

Livrables :
1. Dépôt de plugins (GitHub Packages)
2. Interface UI : "Store" Gaia
3. Système de notation/avis
4. Monétisation (gratuit/premium)

Types de plugins :
- Intérations (Spotify, Philips Hue, etc.)
- Outils (calculatrice, météo, etc.)
- Jeux (quiz, puzzles, etc.)
- Thèmes (skins, palettes, etc.)

Sécurité (TRUST=0) :
- Review manuelle (modération)
- Sandbox d'exécution
- Permissions explicites
- Signature obligatoire
```

---

## 📅 Timeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              TIMELINE                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  SEMAINE 1-2        MOIS 1-2           MOIS 2-3          MOIS 3-6          │
│  ┌──────────┐      ┌──────────┐       ┌──────────┐       ┌──────────┐      │
│  │ CONSO-   │      │ ENRICHI- │       │ FEATURES │       │ ÉCOSYSTÈME│      │
│  │ LIDATION │ ───► │ SSEMENT  │ ────► │ AVANCÉES │ ────► │          │      │
│  └──────────┘      └──────────┘       └──────────┘       └──────────┘      │
│       │                 │                  │                  │             │
│  • Refactor       • Qdrant RAG       • Gaia 3D          • Marketplace     │
│  • Firewall       • Multi-LLM        • Unreal Engine    • Multi-user      │
│  • RJ45           • Plugin SDK       • OAuth QR         • i18n            │
│  • Tests 100%     • Mobile gateway   • Mesh 4 devices   • GDPR            │
│                                                                             │
│  ▼ JALONS                                                                             │
│  ─────────────────────────────────────────────────────────────────────────  │
│  J1: Refactor done       J5: Qdrant live     J9: 3D export     J13: Store  │
│  J2: Firewall OK         J6: LLM router      J10: UE5 bridge   J14: i18n   │
│  J3: Mini-PC ping        J7: Plugin SDK      J11: OAuth QR     J15: GDPR   │
│  J4: Tests 100%          J8: Mobile PWA      J12: Mesh live    J16: Launch │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📈 Métriques de succès

| Métrique | Actuel | Court terme | Moyen terme | Long terme |
|----------|--------|-------------|-------------|------------|
| **Tests** | 90.8% | 100% | 100% | 100% |
| **Fichiers > 300L** | 5 | 0 | 0 | 0 |
| **Devices connectés** | 1 | 2 | 4 | 4+ |
| **Modèles IA** | 13 | 13 | 15 | 20+ |
| **Plugins** | 0 | 0 | 5 | 50+ |
| **Utilisateurs** | 1 | 1 | 2 | 10+ |
| **Uptime** | 95% | 99% | 99.9% | 99.99% |

---

## 🎯 Critères de sortie

### Court terme (2 semaines)
- [ ] Tous les fichiers UI < 300L
- [ ] Firewall Ollama configuré
- [ ] Mini-PC joignable (mesh actif)
- [ ] Tests 100% passent
- [ ] Documentation API publiée

### Moyen terme (3 mois)
- [ ] Qdrant RAG opérationnel
- [ ] Multi-LLM orchestrator live
- [ ] 4 devices connectés (mesh)
- [ ] Plugin SDK V1
- [ ] Mobile gateway (iPhone)

### Long terme (6 mois)
- [ ] Gaia 3D opérationnel
- [ ] Unreal Engine bridge live
- [ ] Marketplace actif
- [ ] Mode multi-user
- [ ] i18n complète (10 langues)

---

## ⚠️ Risques et mitigations

| Risque | Probabilité | Impact | Mitigation |
|--------|-------------|--------|------------|
| **Mini-PC HS** | Moyenne | Haute | Test hardware, backup config |
| **Docker crash** | Basse | Moyenne | Restart auto, monitoring |
| **Firewall bloqué** | Moyenne | Haute | Admin PowerShell, GPO |
| **Plugin malveillant** | Basse | Haute | Sandbox, review, signature |
| **Latence réseau** | Moyenne | Moyenne | QoS, RJ45 prioritaire |

---

## 📁 Fichiers de roadmap

| Fichier | Contenu |
|---------|---------|
| `ROADMAP-COMPLETE.md` | Roadmap complète 2026-2027 |
| `AVANT-APRES-2026.html` | Comparaison avant/après |
| `ROADMAP-2026.html` | Roadmap visuelle |
| `FEUILLE-DE-ROUTE.md` | Bilan 5 phases |
| `PLAN-DEVELOPPEMENT.md` | Ce document |

---

**Plan créé le 8 septembre 2026. Prochaine mise à jour : fin de la phase court terme.**
