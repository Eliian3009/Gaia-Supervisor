# Paquet corrections A–L + Trust=1

Snapshot d’origine : `gaia-supervisor-sources-complets.md` (1478 fichiers).
Ce paquet **ne réécrit pas** le snapshot : il corrige le dépôt vivant `Gaia-Supervisor`
avec des patches ciblés à fort impact, puis ajoute une base **Trust=1 bornée**.

## 1. Tableau appliqué

| # | Fichier | Sévérité | Correction | Pourquoi |
|---|---------|----------|------------|----------|
| A | `core/mqtt_heartbeat.py` | P0 | Suppression du 2ᵉ bloc `_run/start/stop/status` | La 2ᵉ définition écrasait la 1ʳᵉ sans erreur |
| B | `core/audit_log.py` | P0 | `hmac.compare_digest` | L’ancien `==` sur SHA256 n’était **pas** constant-time |
| C | `core/confirm_tokens.py` | P0 | Éviction FIFO `OrderedDict.popitem(last=False)` | `_USED.clear()` à 501 rendait les jetons Trust=0 rejouables |
| D | `core/autopilot.py` | P0 | Branche Enum morte retirée + cache `_BASE_CACHE` | `type(obj).__class__.__name__` ≠ `"EnumType"` jamais |
| E | `deploy/pc-puissance/setup.ps1` | P0 | `Write-Système` → `Write-Success` | CommandNotFoundException au boot |
| F | `core/gaia_common.py` | P1 | Cache `load_cfg` par mtime + invalidation `set_cfg` | I/O JSON ×1000+/session |
| G | `core/dpi.py` | P1 | Cache `_PROFILE_CACHE` + `invalidate_display_profile` | ctypes USER32 répétés |
| H | `core/memory_store.py` | P1 | `Path(GAIA_BASE) / "memory"` | `str + "/memory"` fragile cross-OS |
| I | (avec D) | P1 | `_base()` memoïsé | Redondance `_queue_path` / `_audit_path` |
| J | `core/version_meta.py` | P2 | `elif wrap`/`else` fusionnés | Code mort identique |
| K | `core/agents/routing.py` | P2 | Suppression `__all_coverage__` | Faux dunder, non reconnu par Python |
| L | `core/gaia_common.py::parse_json` | P2 | Extracteur `{…}` équilibré | Regex `\{.*\}` greedy + DOTALL |

## 2. Trust=1 (nouveau)

Ajouts :
- `core/trust_mode.py` — zones green / amber / red, budget, sandbox, journal
- `core/undo.py` — snapshots 5 min pour actions ambre

**Ce que Trust=1 n’est pas** : « tout ouvert ».
C’est l’inverse du défaut (exécution libre) **avec** quatre garde-fous :
journal obligatoire, budget 20/min & 200/h, sandbox d’écriture, undo 5 min.
Liste **rouge** (mail réel, wifi/bt, shell, déploiement, suppressions vault) :
toujours confirmation, même en Trust=1.

Activation (session uniquement, **non persistante**) :
```python
from trust_mode import set_mode, check
set_mode("trust1")
d = check("generate")          # allowed
d = check("confirm_send")      # needs_confirm=True
```
Ou `GAIA_TRUST_MODE=trust1` pour la session process.
Au redémarrage → Trust=0.

**Non branché encore** dans `apps/base.py` / UI : modules prêts, câblage volontaire
dans un commit suivant (badge sidebar + hook `call_tool`).

## 3. Vérifications faites

- `ast.parse` OK sur tous les fichiers touchés
- `mqtt_heartbeat` : 1 seul `def _run`
- `setup.ps1` : plus de `Write-Système`
- smoke `trust_mode` : green libre, red bloqué, mode non persistant

## 4. Suite recommandée

1. Hook `trust_mode.check` dans `call_tool` / `nl_intents`
2. Badge UI Trust=0/1 + bouton « Annuler 5 min »
3. `pytest -q -m "not slow and not network"`
4. Micro-bench `cfg()` avant/après (`scripts/bench_features.py`)
5. Ticket P2 déjà traité ici ; passe dédiée `pentest_hub` / `tauri.ts` plus tard

## 5. Ce qui reste hors scope (volontaire)

- `rust/` / `rust_core/` → `cargo clippy` + tests
- `desktop/src/**/*.tsx` + `tauri.ts` → passe TS dédiée
- Harmonisation FR/EN des commentaires → décision de politique langue
- Les 1478 fichiers du snapshot md → non réécrits (traçabilité tag `v1.0-opal-gravure`)

## Addendum — Trust=1 supervisé (confirmation toujours requise)

Décision produit : **Trust=1 est activable**, mais :

1. L'activation exige un dialogue Oui/Non (user_confirmed=True).
2. Chaque action hors zone verte exige encore une confirmation utilisateur,
   même en Trust=1 (check(..., user_confirmed=...)).
3. Trust=1 n'est pas persistant (retour Trust=0 au redémarrage).
4. UI : pastille TrustBadge dans la sidebar expert.

Fichiers : core/trust_mode.py, ui/trust_controls.py, ui/expert_sidebar.py.
