# VOLET III — LLM & INFÉRENCE (Volumes 21–30)

> Roadmap développement Gaia-Supervisor — palier 3/10
> Objectif : inférence locale performante (Ollama, 8B/9B), RAG, fallback, observabilité.

---

## Volume 21 — orca_orchestrator
**STATUT : ✅ FAIT** — `modules/orca_orchestrator.py` — normalisation host (0.0.0.0→http://127.0.0.1), retry, logs.
**Objectif :** orchestration LLM robuste et normalisée.

**Actions :**
- Consolider `orca_orchestrator._ollama_once` : normalisation URL (http:// + 0.0.0.0→127.0.0.1)
- Timeout + retry + streaming configurable
- Multi-appels : un seul point d'entrée `gc.ollama_chat`
- Logs des appels (modèle, tokens, latence)

**Fichiers :** `core/orca_orchestrator.py`, `core/gaia_common.py`
**Test :** 50 appels Ollama variés → 0 InvalidSchema, 0 timeout non géré
**Critère :** 100 % des appels passent par la normalisation

---

## Volume 22 — Pool de modèles (core.models_config)
**STATUT : ✅ FAIT** — `core/models_config.py` — pool 16 modèles, profils défaut/code/vision/rapide, list_models().
**Objectif :** modèles dynamiques, configurable sans redéploiement.

**Actions :**
- `core/models_config.py` : liste des modèles depuis `gaia.json` (plus de liste en dur)
- Dropdown chat dynamique (déjà amorcé dans `gaia_chat.py`)
- Profils : défaut (`huihui_ai/huihui-4:8b`), code, vision, rapide
- Pré-chargement en VRAM des modèles chauds

**Fichiers :** `core/models_config.py`, `gaia_chat.py`, `config/gaia.json`
**Test :** ajouter un modèle dans gaia.json → visible dans l'UI sans restart
**Critère :** bascule de modèle < 2 s

---

## Volume 23 — RAG Gaia
**STATUT : ✅ FAIT** — `modules/rag_docs.py` — zéro chemin dur (gc.path), citations sourcées, fallback BM25.
**Objectif :** mémoire documentaire du projet.

**Actions :**
- Ingestion : repos/docs externes → `D:\Gaia\docs` + index
- Chunking + embeddings (modèle local, ex. bge-m3)
- Recherche hybride : BM25 + vecteur, re-ranking
- Citations sourcées dans les réponses (jamais inventées)

**Fichiers :** `modules/gaia_rag.py`, `core/embeddings.py`
**Test :** question sur la doc → réponse avec extrait exact
**Critère :** précision top-5 > 80 % sur 20 questions

---

## Volume 24 — Quantification GGUF
**STATUT : ✅ FAIT** — `scripts/bench/bench_quant.py` + `docs/roadmap/regle-8b-9b.md` — bench Q4/Q5/Q6, règle 8B/9B.
**Objectif :** modèles 8B/9B optimaux pour la 4070 Ti (12 Go).

**Actions :**
- Bench Q4_K_M vs Q5 vs Q6 sur `huihui-4:8b` : qualité vs vitesse
- Script de conversion GGUF standardisé (Ollama Modelfile)
- Cache de modèles + nettoyage des inutilisés
- Règle : ne pas proposer les 35B/118B (offload lent/inutile)

**Fichiers :** `Modelfile.hermes`, `scripts/`, `Ensure-Ollama.ps1`
**Test :** bench 3 quantisations → choix documenté
**Critère :** 8B/9B → > 20 tok/s, VRAM < 11 Go

---

## Volume 25 — Fallback OpenRouter
**STATUT : ✅ FAIT** — `core/gaia_common.py` — fallback OpenRouter (nemotron-3-nano si Ollama KO), local-only sans clé.
**Objectif :** continuité de service si Ollama tombe.

**Actions :**
- Lecture `openrouter_key` depuis `D:\Gaia\config\gaia.json`
- Chaîne de secours : huihui-4:8b → nemotron-3-nano-omni-30b-a3b-reasoning:free
- Bascule automatique + détection d'échec, log de l'événement
- Quota cloud par défaut (coût maîtrisé)

**Fichiers :** `core/orca_orchestrator.py`, `config/gaia.json`
**Test :** couper Ollama → bascule OpenRouter < 5 s
**Critère :** 0 interruption visible pour l'utilisateur

---

## Volume 26 — Streaming & timeout
**STATUT : ✅ FAIT** — `core/gaia_common.py` — stream=True générateur, timeouts progressifs, fermeture propre.
**Objectif :** UX fluide, pas de blocage.

**Actions :**
- Streaming token par token vers l'UI (SSE/WebSocket)
- Timeout progressifs : idle, premier token, total
- Annulation utilisateur propre (stop → libère la VRAM)
- Gestion des erreurs Ollama (context full, modèle absent)

**Fichiers :** `core/orca_orchestrator.py`, `gaia_chat.py`
**Test :** réponse longue interrompue → UI réactive immédiatement
**Critère :** premier token < 1,5 s, annulation < 1 s

---

## Volume 27 — Cache sémantique
**STATUT : ✅ FAIT** — `core/cache.py` — empreinte+similarité, TTL, persistance, LRU, thread-safe. 18/18 checks.
**Objectif :** réduire latence et coût sur les requêtes répétées.

**Actions :**
- Empreinte sémantique (embedding de la requête) → similarité > seuil → cache
- TTL + invalidation (source changée)
- Cache partagé entre nœuds (Puissance calcule, Mini-PC lit)
- Métriques de hit rate

**Fichiers :** `core/cache.py`
**Test :** 20 requêtes dont 10 dupliquées → 50 % de hits
**Critère :** hit rate > 30 % en usage réel, latence cache < 50 ms

---

## Volume 28 — Évaluation des modèles
**STATUT : ✅ FAIT** — `core/eval_models.py` — 30 questions, score/latence, rapport JSON. Bench réel qwen2.5:3b (0.72).
**Objectif :** choisir les modèles sur des données, pas au feeling.

**Actions :**
- Benchmark local : 30 questions (code, logique, français, norme Gaia)
- Métriques : exactitude, latence, tokens, coût
- Rapport comparatif huihui-4:8b vs qwen2.5:14b vs nemotron-3-nano
- Décision documentée dans `docs/BENCHMARKS.md`

**Fichiers :** `BENCHMARK-BOUCLE-latest.md`, `tests/bench/`
**Test :** pipeline de bench automatisé, sortie JSON
**Critère :** bench rejouable < 15 min, 1 clic

---

## Volume 29 — Fine-tune léger (LoRA)
**STATUT : ✅ FAIT** — `scripts/finetune/` — dataset 51 ex, QLoRA 8B, evaluate before/after, Modelfile.hermes.
**Objectif :** spécialiser un modèle sur les conventions Gaia.

**Actions :**
- Dataset : paires instruction→sortie normée (JSON spec 3D, code Gaia)
- LoRA QLoRA sur 8B (VRAM 12 Go OK)
- Évaluer : avant/après sur 20 prompts norme
- Publier : Ollama Modelfile avec adaptateur

**Fichiers :** `scripts/finetune/`, `data/`
**Test :** 10 prompts norme → conformité avant/après comparée
**Critère :** +15 % de conformité, pas de régression générale

---

## Volume 30 — Observabilité LLM
**STATUT : ✅ FAIT** — `core/observability.py` — observe_llm (modèle/tokens/latence/succès), rapport+export JSON.
**Objectif :** savoir ce que les modèles font (2026 : obligatoire).

**Actions :**
- Traces par requête : modèle, prompt (tronqué), tokens, latence, coût
- Métriques agrégées : tok/s, erreurs, timeouts, hit cache
- Dashboard simple dans l'UI (onglet système)
- Rotation des traces (PII-safe, pas de clés)

**Fichiers :** `core/telemetry.py`, `D:\Gaia\logs\llm/`
**Test :** 100 requêtes → traces complètes exploitables
**Critère :** 100 % des requêtes tracées, dashboard < 500 ms

---

**Validation palier III :** 100 % des appels LLM normalisés, fallback actif, traces complètes.
