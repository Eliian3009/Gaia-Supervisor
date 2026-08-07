# VOLET X — QUALITÉ, TESTS & OBSERVABILITÉ (Volumes 91–100)

> Roadmap développement Gaia-Supervisor — palier 10/10
> Objectif : discipline de qualité professionnelle — suite verte, observabilité (2026 : 8 % des déploiements seulement), zéro régression.

---

## Volume 91 — Tests unitaires (pytest)
**Objectif :** filet de sécurité au niveau unité.

**Actions :**
- Couvrir : `gaia_common` (cfg, ok/err, subprocess), dispatcher, registry, cache
- Fixtures pour gaia.json de test (isolé du runtime)
- CI : `pytest` avant chaque build (gate)
- Métrique : couverture par module (rapport)

**Fichiers :** `tests/`, `conftest.py`
**Test :** `pytest` → suite verte
**Critère :** couverture ≥ 70 % sur le noyau, 0 test flaky

---

## Volume 92 — Tests d'intégration
**Objectif :** les modules fonctionnent ensemble.

**Actions :**
- `test_integrations_smoke.py` : boot → bus → registry → 3 modules
- Environnement de test : ports dédiés, chemins temporaires
- Ordre déterministe, isolation (pas d'état partagé)
- Rapport : modules OK/échec

**Fichiers :** `tests/integration/`, `smoke_test.py`
**Test :** smoke complet → exit 0
**Critère :** 100 % des intégrations testées à chaque release

---

## Volume 93 — Revue de code (LLM + humain)
**Objectif :** qualité contrôlée avant merge (Trust=0).

**Actions :**
- Workflow revue (fait) : Nemotron relit les PENDING → diffs par batch P0 (bugs/secu) puis P1 (norme) → validation user
- Revue COMPLÈTE sur tout le code, pas seulement les fichiers modifiés
- Multi-modèles : DeepSeek via OpenRouter, qwen2.5:14b local (pas Nemotron seul)
- Gate : 0 fail P0 avant merge

**Fichiers :** `REVIEW-BOUCLE-latest.md`, `docs/`
**Test :** relancer une revue complète → 0 P0
**Critère :** délai revue < 1 h, 0 bug P0 en prod

---

## Volume 94 — Observabilité centralisée
**Objectif :** visibilité complète (2026 : non négociable).

**Actions :**
- Traces : chaque requête LLM, outil, API (id, durée, erreur)
- Métriques : latence, taux d'erreur, tokens, file d'attente
- Logs structurés JSON (déjà amorcé) + corrélation trace/log
- Vue : `D:\Gaia\logs\` + tableau de bord simple

**Fichiers :** `core/telemetry.py`, `core/logger.py`
**Test :** 100 requêtes → traces corrélées aux logs
**Critère :** 100 % des requêtes tracées, recherche < 1 s

---

## Volume 95 — Monitoring & santé
**Objectif :** détecter avant l'utilisateur.

**Actions :**
- Healthchecks : CPU, RAM, VRAM, disque, services, bus
- Alerte ntfy si seuil dépassé (disque > 85 %, service down)
- Watcher : os.py parent ALIVE + enfants
- Auto-remediation : redémarrage du service défaillant (max 3×)

**Fichiers :** `core/health.py`, `supervisor.py`
**Test :** tuer un service → alerte + redémarrage
**Critère :** détection < 30 s, auto-réparation < 60 s

---

## Volume 96 — Profiling performance
**Objectif :** identifier et éliminer les goulots.

**Actions :**
- Profiler : boot, chat, RAG, vision, 3D
- Mesures de référence (baseline) versionnées
- Chasse aux fuites : mémoire UI (QWidget), VRAM, threads
- Optimisations ciblées (jamais de refactor cosmétique)

**Fichiers :** `tests/perf/`, `docs/BENCHMARKS.md`
**Test :** profile complet → rapport
**Critère :** boot < 30 s, UI < 100 ms par action, 0 fuite détectée

---

## Volume 97 — Documentation à jour
**Objectif :** le repo raconte la vérité.

**Actions :**
- Docs vivantes : ARCHITECTURE, CONVENTIONS, README, FEUILLE-DE-ROUTE
- Chaque volume de cette roadmap → sa section de doc
- Exemples copier-coller testés (pas inventés)
- Vérification : liens valides, commandes reproductibles

**Fichiers :** `docs/`
**Test :** audit docs → 0 lien mort, 0 commande fausse
**Critère :** 100 % des docs vérifiées à chaque release

---

## Volume 98 — Audit d'accessibilité
**Objectif :** utilisable par tous.

**Actions :**
- Contraste AA sur le thème (vérifié automatiquement)
- Navigation clavier complète (fait en Volume 37 → étendre)
- Tailles de police, zoom, daltonisme (palette de secours)
- Écran de lecture : lecteurs d'écran compatibles (labels)

**Fichiers :** `ui/theme.qss`, `tests/accessibility/`
**Test :** checklist WCAG 2.1 AA sur l'UI
**Critère :** 100 % des critères applicables OK

---

## Volume 99 — Boucle bêta & feedback
**Objectif :** améliorer avec de vrais usages.

**Actions :**
- Build bêta versionné (channel bêta dans l'updater)
- Collecte de feedback structurée (formulaire local)
- Journal des demandes : triées P0/P1/P2 (voir norme revue)
- Revue post-release : ce qui a marché, ce qui a cassé

**Fichiers :** `docs/FEEDBACK.md`, `core/updater.py`
**Test :** 1 cycle bêta complet → 10 demandes triées
**Critère :** cycle < 2 semaines, décisions tracées

---

## Volume 100 — Livraison professionnelle
**Objectif :** Gaia v1.0 stable, prête pour le monde réel.

**Actions :**
- Geler les features, focus stabilité 2 semaines
- Suite complète verte + audit 31/31 + pen-test 0 fail
- Release finale : tag v1.0, EXE, docs, notes, archive
- Cérémonie de validation : checklist finale signée

**Fichiers :** `VERSION`, `CHANGELOG.md`, `docs/`
**Test :** checklist release complète → tout ✅
**Critère :** v1.0 livrée, 0 known issue bloquant

---

**Validation palier X :** suite verte 100 %, observabilité 100 %, v1.0 livrée.
