# API Auto-Générée — Gaia-Opal

> Documentation vivante générée statiquement (V179).

## `core/webhooks`
_core/webhooks.py — V175 : webhooks & événements._

**Fonctions publiques :**
- `enable()` — 
- `disable()` — 
- `is_enabled()` — 
- `register(event, action_fn)` — Lie un événement interne à une action (callback).
- `emit(event, payload)` — Déclenche toutes les actions liées à un événement interne.
- `handle_webhook(name, body)` — Point d'entrée webhook (appelé par l'API publique V172).
- `list_hooks()` — 

## `core/multiuser`
_core/multiuser.py — V176 : multi-utilisateur complet._

**Fonctions publiques :**
- `add_user(name, role, password)` — 
- `authenticate(name, password)` — 
- `get_user(name)` — 
- `can(name, permission)` — 
- `set_active_user(name)` — 
- `active_user()` — 
- `list_users()` — 
- `status()` — 

## `core/trust_guard`
_core/trust_guard.py — V177 : garde-fous Trust._

**Fonctions publiques :**
- `level(action)` — 
- `policy(action, policy)` — Définit la politique pour un niveau (0-3) : deny/ask/allow.
- `check(action, context)` — Évalue si une action est autorisée.
- `audit(action, ok, reason)` — Enregistre un événement de garde-fou (pour traçabilité V157).
- `report()` — 

## `core/data_export`
_core/data_export.py — V178 : export de données._

**Fonctions publiques :**
- `export_bundle(path)` — Exporte l'état utilisateur vers un fichier .gaia (JSON).
- `import_bundle(path)` — Importe (fusionne) un bundle exporté. Non destructif : ajout/MAJ.
- `list_exports(dir)` — 
- `status()` — 

## `core/unified_memory`
_core/unified_memory.py — V167 : mémoire unifiée._

**Fonctions publiques :**
- `remember(kind)` — Écrit un souvenir dans la mémoire choisie.
- `recall(query, limit, sources)` — Interroge toutes les mémoires ; résultats fusionnés, triés par score.
- `forget(kind, mem_id, text)` — Efface un souvenir. Id requis pour episodic/semantic ; key pour profile.
- `status()` — 

## `core/benchmark`
_core/benchmark.py — V170 : benchmark continu._

**Fonctions publiques :**
- `bench_routeur()` — 
- `bench_memoire()` — 
- `bench_observabilite()` — 
- `bench_autodiag()` — 
- `record(tag)` — Exécute tous les benchmarks et enregistre le run daté.
- `history(metric, key, limit)` — Série temporelle d'une métrique (ex: routeur.ms).
- `regression(pct, metric, key)` — Compare la médiane des 3 derniers runs vs les 3 précédents (> pct %).
- `status()` — 

## `modules/public_api`
_modules/public_api.py — V172 : API publique._

**Fonctions publiques :**
- `start(port, host)` — 
- `stop()` — 
- `status()` — 

## `core/marketplace`
_core/marketplace.py — V171 : marketplace publique._

**Fonctions publiques :**
- `publish(category, name, artifact, description, version, author)` — Publie un artefact (preset ou plugin) au catalogue.
- `search(query, category)` — 
- `list_all(category)` — 
- `install_item(item_id)` — Installe un artefact du catalogue : preset (V142) ou plugin (V159).
- `remove(item_id)` — 
- `status()` — 

## `core/skill_market`
_core/skill_market.py — V173 : skills communautaires._

**Fonctions publiques :**
- `publish_skill(name, content, description, version, author, category)` — Publie un skill (contenu markdown). Trust=0 : stocké comme texte.
- `search_skills(query, category)` — 
- `list_skills(category)` — 
- `get_skill(skill_id)` — 
- `install_skill(skill_id, dest)` — Installe un skill : écrit <dest>/<name>/SKILL.md (jamais d'exécution).
- `remove_skill(skill_id)` — 
- `status()` — 

## `core/integration_hub`
_core/integration_hub.py — V174 : intégrations tierces._

**Fonctions publiques :**
- `probe(integ_id)` — Teste l'état réel d'une intégration (lecture seule).
- `list()` — 
- `enable(integ_id)` — Active une intégration déclarée (charge son module si présent).
- `disable(integ_id)` — 
- `status()` — 
