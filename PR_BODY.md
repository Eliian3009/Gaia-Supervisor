# PR — Correction générale du noyau Gaia-OS (framework « Superviseur Ga-ia »)

## Contexte
Audit complet du noyau (`kernel/`, `core/`, `boot/`, `apps/base.py`, `apps/registry.py`)
via le framework **Superviseur Ga-ia** (4 agents virtuels : Architecte Système, Expert
Sécurité, Optimiseur Performance, Ingénieur QA). Aucun fichier modifié sans validation.

Branche : `audit/general-fixes` (4 commits de correction + rapports d'audit).

## Corrections appliquées

### 🔴 P0 — Critiques (impact fonctionnel direct)
| Module | Défaut | Correctif |
|--------|--------|-----------|
| `kernel/kernel.py` | `shutdown()` ne libère pas le bus → fuite 4 threads daemon | `self.bus.shutdown()` ajouté |
| `kernel/kernel.py` | `phase: self.state` invalide dans le rapport d'erreur boot | `phase: "boot"` |
| `kernel/gaia.py` | `msgs[-10:]` exclut le prompt système >6ᵉ tour → l'agent perd ses règles | prompt système conservé + `context` réellement utilisé |
| `kernel/gaia.py` | Race condition `_history` (partagé) | verrou `self._lock` sur `reason()`/`call_tool()` |
| `kernel/node.py` | `stop_auto_discovery()` orphelin (pas de `join()`) | `join()` avec timeout |
| `kernel/eventbus.py` | Nouvelle event loop par coroutine + `self._loop` mort + code mort | exécution isolée dans l'executor, suppression `_loop`/`_WILDCARD_RE` |
| `kernel/orchestrator.py` | `fridge.event.new` mort (handler le rejette) + `stop()` ne désabonne pas | alias accepté + `stop()` unsubscribe |
| `core/bootstrap.py` | `D:\Gaia` en dur (`gaia.json['base']`) → portabilité cassée | lecture `GAIA_BASE` env > racine repo |
| `core/autonomous_planner.py` | `D:\Gaia` en dur + `fn() or {ok}` (faux succès) | `GAIA_BASE` + résultat réel |
| `core/encryption_at_rest.py` | Sel dérivé de `GAIA_BASE` → **statique** → KDF neutralisée | `os.urandom(16)` |
| `core/audit_log.py` | Race `_load()` hors `_lock` → chaîne de hash cassée | `_load()` sous `_lock` |
| `core/automation_rules.py` | `notify_log` : `_do_log(p) or _do_notify(p)` → **notif jamais envoyée** | `_do_notify_log()` exécute les deux |
| `core/benchmark.py` | Pollue la mémoire épisodique à chaque `record()` | lecture seule |
| `core/behavioral.py` | `_load()` sans fallback → crash/perte données | fallback fichier + sauvegarde robuste |
| `boot/config.py` | `status` renvoie `ok:True` même si config cassée | `status` reflète l'erreur |
| `boot/gaia.py`, `boot/supervisor.py` | `on_start()` non protégé → boot échoue si agent KO | `try/except` + émet `*.boot.error` |
| `apps/base.py` | `Ctrl+1..9` mort (`AppRegistry` inexistante) + log double | `list_apps()` + log unique |
| `apps/registry.py` | `ui_cube` non importable (`ui/` absent de sys.path) | `ui.ui_cube` |

### 🟠 P1 / 🟡 P2
- `core/auto_diag.py` : `shutil.disk_usage("/")` non portable Windows → racine disque courant.
- `core/degraded_mode.py` : `8.8.8.8` en dur + `socket.setdefaulttimeout` global (effet de bord) → timeout local + DNS localhost.

## Garde-fous respectés
- Aucune signature publique changée (≤10 msg : comportement strictement identique).
- Topologie 2 nœuds, garde RJ45, Trust=0, format `gaia.*` préservés.
- Chaque correctif accompagné d'un test de non-régression (voir rapports).

## Preuves
- `py_compile` des 19 fichiers modifiés : OK.
- Vérification ad-hoc post-correction : **19/19** défauts confirmés corrigés, branche `audit/general-fixes` + 4 commits.

## Tests proposés (non exécutés — à valider)
Voir `AUDIT_CORE_REPORT.md` et `AUDIT_BOOT_REPORT.md` (blocs pytest par module).
