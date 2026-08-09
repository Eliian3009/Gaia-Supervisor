# AUDIT CORE & ARCHITECTURE — Gaia-Opal v1.1.1-opal

**Date:** 2026-08-05  
**Agent:** AGENT 1 — Core & Architecture  
**Scope:** `kernel/`, `boot/`, `core/gaia_common.py`, `modules/agent_loop.py`, `kernel/tool.py`, entry points (`os.py`, `gaia_opal.py`), `bootstrap.py`

---

## 1. RÉSUMÉ EXÉCUTIF

| Métrique | Valeur | Statut |
|----------|--------|--------|
| Kernel boot | ✅ OK (4 services: config, agent_loop, auto_eval, gaia_boot) | Stable |
| ToolRegistry | ✅ 303 outils découverts (21 catégories) | Fonctionnel |
| Agent Loop O-R-A-V | ⚠️ Tourne mais imports bruyants (cv2/numpy) | À corriger |
| GAIA_BASE centralisé | ⚠️ Détection OK mais `gaia.json` + `bootstrap.py` ont `D:\Gaia` en dur | **P0** |
| Config unique (`gaia_common.cfg`) | ❌ Fichier manquant, refs dans `kernel/boot.py` + `kernel/kernel.py` | **P0** |
| Bootstrap idempotent | ⚠️ Oui mais `D:\Gaia\site_ext` en dur | **P0** |
| Thread safety / cleanup | ⚠️ Threads autonomie / eventbus / node discovery sans shutdown propre | **P0** |
| Entry points | ✅ `gaia_opal.py` charge bootstrap en premier | OK |

---

## 2. CONSTATS DÉTAILLÉS PAR COMPOSANT

### 2.1 `bootstrap.py` — **P0: Chemin dur `D:\Gaia\site_ext`**

**Lignes 49-51:**
```python
_SITE_EXT = r"D:\Gaia\site_ext"
if os.path.isdir(_SITE_EXT) and _SITE_EXT not in sys.path:
    sys.path.insert(0, _SITE_EXT)
```

**Problème:** Viole la NORME CONVENTIONS.md §1 — « Ne pas coder `D:\Gaia` en dur ».  
**Impact:** Casse la portabilité (worktree isolé, Mini-PC, CI).  
**Correctif:** Utiliser `GAIA_BASE / "site_ext"` via `gaia_common.PATHS` ou variable d'env `GAIA_SITE_EXT`.

---

### 2.2 `gaia.json` — **P0: Chemin dur `D:\Gaia`**

**Ligne 2:**
```json
"base": "D:\\Gaia"
```

**Problème:** Même violation NORME. `gaia_common._detect_gaia_base()` ignore ce champ car il détecte le repo via `os.py`/`gaia_opal.py`.  
**Impact:** Confusion source de vérité ; `gaia.json` non utilisé pour `GAIA_BASE`.  
**Correctif:** Supprimer `"base"` ou le rendre relatif/environnement.

---

### 2.3 `gaia_common.cfg` — **P0: Fichier manquant, refs orphelines**

**Références trouvées:**
- `kernel/boot.py` lignes 31-38: `from gaia_common.cfg import get_config`
- `kernel/kernel.py` lignes 74-79: `from gaia_common.cfg import get_config`
- `kernel/audit.py` lignes 35-52: `_load_config()` tente de charger `gaia_common.cfg`

**Problème:** Le fichier n'existe pas (ni à la racine, ni dans `core/`). Les imports échouent silencieusement (`try/except pass`), masquant l'absence de config centralisée.  
**Impact:** 
- `kernel/boot.py` `ensure_syspath()` fallback sur défauts `["core", "modules", "kernel"]` — ajoute `kernel/` au `sys.path` (interdit par NORME §2)
- `kernel/kernel.py` `_resolve_root()` fallback sur `cwd` — moins fiable
- Audit `Gaialyzer` ne peut pas lire `tombstones` / `required_files` config

**Correctif:** Créer `gaia_common.cfg` (YAML) à la racine avec schéma minimal, ou supprimer les refs et documenter que `gaia_common.DEFAULTS` + `gaia.json` + env sont les seules sources.

---

### 2.4 `kernel/tool.py` — ToolRegistry **P0: Pollution `sys.path` + échecs silencieux bruyants**

**Problèmes:**
1. **Lignes 175, 386-396:** `sys.path.insert(0, str(PROJECT))` + ré-insertion `root` + suppression `kernel/` — mais **pas de nettoyage** des paths ajoutés par `scan_modules()` / `get_tool_registry()`.
2. **Ligne 184-186:** `try/except: pass` silencieux — mais les erreurs `cv2` (numpy 2.x) polluent `stderr` massivement (voir test agent_loop).
3. **Ligne 330 `scan_all()`:** Ordre `scan_modules()` → `scan_kernel()` → `scan_skills()` → `scan_gaia_manifest()` → `scan_integrations()`. Si `scan_modules()` plante sur un module, les scans suivants ne s'exécutent pas (car exception non catchée au niveau `scan_all`).

**Impact:** 
- `sys.path` pollué après premier appel `get_tool_registry()`
- Import errors bruyants masquent vrais problèmes
- Registre incomplet si un module casse tôt

**Correctif:** 
- Context manager pour `sys.path` temporaire
- Log structuré des échecs d'import (via `gaia_common.log_event`)
- `scan_all()` résilient : chaque `scan_*()` dans son `try/except` propre

---

### 2.5 `modules/agent_loop.py` — **P0: Gestion threads + cleanup**

**Problèmes:**
1. **Lignes 470-473:** Variables globales `_agent_loop_instance`, `_autonomy_thread`, `_autonomy_stop`, `_autonomy_lock` — pas de nettoyage à l'arrêt du processus.
2. **Ligne 500-505:** `stop_autonomy_thread()` utilise `thr.join(timeout=2.0)` mais `_autonomy_loop()` fait `_autonomy_stop.wait(timeout=max(5.0, interval))` — **timeout join < wait** → thread peut ne pas s'arrêter.
3. **Ligne 524-526:** `if threading.current_thread() is _autonomy_thread:` — comparaison d'identité fragile (ne marche pas si thread recréé).
4. **Ligne 115:** `self._lock = threading.Lock()` — utilisé dans `observe/reason/act/verify` mais pas dans `run_cycle` pour `self.state.iteration` (race condition possible).
5. **Ligne 453-462:** `_run_cycle_resilient()` catch tout mais retourne `status: failed` — pas de distinction erreur temporaire / fatale.

**Impact:** Fuites threads, arrêt non propre, race conditions, diagnostics pauvres.

**Correctif:** 
- `threading.Event` pour stop + `join()` avec timeout > interval
- `weakref` ou `threading.local` pour instance
- `RLock` partagé pour tout état mutable
- Enumération erreurs + retry policy

---

### 2.6 `boot/*.py` — **P0: Pollution `sys.path` redondante**

**Fichiers concernés:**
- `boot/agent_loop.py` lignes 11-14
- `boot/config.py` lignes 11-12
- `boot/gaia.py` lignes 11-12

**Pattern répété:**
```python
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "modules") not in sys.path:
    sys.path.insert(0, str(ROOT / "modules"))
```

**Problème:** `bootstrap.py` (importé en **premier** par `gaia_opal.py` et `supervisor.py`) fait déjà ce travail. Ces insertions redondantes :
- Polluent `sys.path` (doublons possibles si ordre d'import change)
- Violent le principe « bootstrap premier import » (CONVENTIONS.md §2)

**Correctif:** Supprimer ces blocs — faire confiance à `bootstrap.py`.

---

### 2.7 `kernel/kernel.py` — **P0: `_sys_path_injected` non thread-safe + `kernel/` dans path**

**Lignes 38, 169-171:**
```python
_sys_path_injected: bool = False
# ...
if not Kernel._sys_path_injected:
    sys.path.insert(0, str(self.root))
    Kernel._sys_path_injected = True
```

**Problèmes:**
1. Variable de classe modifiée sans verrou — race condition si `Kernel()` instancié en parallèle (tests, multi-processus).
2. Insère `self.root` (racine repo) — OK, mais `bootstrap.py` le fait déjà. Redondant.
3. `kernel/boot.py` `ensure_syspath()` ajoute `kernel/` au path (ligne 30: `extra_dirs = ["core", "modules", "kernel"]`) — **interdit par NORME §2**.

**Correctif:** Supprimer l'injection dans `Kernel._discover_services()` ; faire confiance à `bootstrap.py`. Corriger `ensure_syspath()` pour exclure `kernel/`.

---

### 2.8 `kernel/config.py` — Wrapper `gaia_common` **P0: Reload module risqué**

**Lignes 27-34:**
```python
import importlib
import core.gaia_common as gaia_common
importlib.reload(gaia_common)
```

**Problème:** `importlib.reload()` sur un module singleton (`gaia_common` a des variables globales `GAIA_BASE`, `_runtime_override`, `CONFIG_PATH`) — **casse l'état** partagé par tout le programme.  
**Impact:** `GAIA_BASE` recalculé, `_runtime_override` perdu, `CONFIG_PATH` potentiellement décalé.  
**Correctif:** Supprimer `reload()` ; `kernel/config.py` doit déléguer à `gaia_common.cfg()` qui gère déjà cache + overrides.

---

### 2.9 `core/gaia_common.py` — **P0: `GAIA_BASE` détection ordre + `gaia.json` ignoré**

**Lignes 50-62:**
```python
def _detect_gaia_base() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env: return Path(env).expanduser().resolve()
    repo = HERE.parent
    if (repo / "os.py").exists() or (repo / "gaia_opal.py").exists():
        return repo.resolve()
    if sys.platform == "win32":
        win_default = _windows_gaia_fallback()  # D:\Gaia
        if win_default.exists(): return win_default
    return repo.resolve()
```

**Problème:** `gaia.json` n'est **jamais lu** pour `GAIA_BASE`. Le champ `"base"` dans `gaia.json` est ignoré.  
**Correctif:** Ajouter lecture `gaia.json` avant fallback Windows, ou documenter que `gaia.json` ne sert qu'aux autres clés.

---

### 2.10 `kernel/eventbus.py` — **P0: ThreadPoolExecutor non shutdown**

**Lignes 32, 155-159:**
```python
self._executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="eventbus")
# ...
def shutdown(self):
    self._executor.shutdown(wait=True)
```

**Problème:** `shutdown()` jamais appelé (pas de hook dans `Kernel.shutdown()` ni `reset_bus()`).  
**Impact:** Fuites threads à l'arrêt.  
**Correctif:** Appeler `bus.shutdown()` dans `Kernel.shutdown()` et `reset_bus()`.

---

### 2.11 `kernel/node.py` — **P0: Auto-discovery thread sans cleanup**

**Lignes 241-258:** `start_auto_discovery()` lance thread daemon, `stop_auto_discovery()` met `_running=False` mais **pas de `join()`**.  
**Correctif:** Ajouter `join(timeout)` dans `stop_auto_discovery()` et appeler depuis `GaiaAgent.on_stop()`.

---

## 3. PLAN DE CORRECTION P0 (ORDRE DE PRIORITÉ)

| # | Fichier | Action | Risque |
|---|---------|--------|--------|
| 1 | `bootstrap.py` | Remplacer `D:\Gaia\site_ext` par `GAIA_BASE / "site_ext"` via `gaia_common.PATHS` | Faible |
| 2 | `gaia.json` | Supprimer `"base"` ou le rendre relatif/env | Faible |
| 3 | `gaia_common.cfg` | **Créer** fichier YAML minimal à la racine | Faible |
| 4 | `kernel/boot.py` | Retirer `"kernel"` de `extra_dirs` dans `ensure_syspath()` | Faible |
| 5 | `kernel/kernel.py` | Supprimer injection `sys.path` dans `_discover_services()` | Faible |
| 6 | `boot/agent_loop.py`, `boot/config.py`, `boot/gaia.py` | Supprimer blocs `sys.path` redondants | Faible |
| 7 | `kernel/config.py` | Supprimer `importlib.reload(gaia_common)` | Moyen |
| 8 | `kernel/tool.py` | Context manager `sys.path` + log structuré erreurs + `scan_all()` résilient | Moyen |
| 9 | `modules/agent_loop.py` | Fix thread cleanup, timeouts, locks, error taxonomy | Élevé |
| 10 | `kernel/eventbus.py` | Appeler `bus.shutdown()` dans `Kernel.shutdown()` | Faible |
| 11 | `kernel/node.py` | `join()` dans `stop_auto_discovery()` | Faible |
| 12 | `core/gaia_common.py` | Lire `gaia.json` pour `GAIA_BASE` (optionnel) | Faible |

---

## 4. VÉRIFICATION AD-HOC REQUISE

Le script `hermes-verify-core.py` doit prouver :
1. ✅ Imports : `bootstrap`, `gaia_common`, `kernel`, `modules.agent_loop`, `kernel.tool`
2. ✅ Kernel boot complet : `created → booting → running` (4 services)
3. ✅ ToolRegistry : 300+ outils, catégories cohérentes, `call()` norme `ok/err`
4. ✅ Agent Loop O-R-A-V : `run_cycle()` retourne `status` valide, pas d'exception
5. ✅ Config centralisée : `gaia_common.cfg(key)` == `gaia.json` + `DEFAULTS` + env
6. ✅ GAIA_BASE : détecté correctement (worktree), pas de `D:\Gaia` en dur
7. ✅ Thread cleanup : `Kernel.shutdown()` + `stop_autonomy_thread()` sans fuite
8. ✅ Entry points : `gaia_opal.py` + `os.py` importent `bootstrap` en premier

---

*Fin du rapport d'audit — Correctifs P0 à appliquer dans l'ordre ci-dessus.*