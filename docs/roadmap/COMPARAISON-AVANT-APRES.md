# 📊 GAIA AVANT / APRÈS — Palier I (Volumes 1-5)

> Comparatif basé sur les diffs git réels (6a11d96 → 0968297), 2026-08-07.
> Repo : Gaia-Opal-Work — branche Ga-ia-pro-merged

## 🔢 Chiffres clés

| Métrique | AVANT | APRÈS | Δ |
|----------|-------|-------|---|
| Fichiers modifiés | — | **36** | +36 |
| Lignes ajoutées | — | **1 517** | +1 517 |
| Lignes supprimées | — | 181 | −181 |
| Fichiers nouveaux | — | **1** (`kernel/transport.py`) | +1 |
| Commits volumes | 1 (roadmap) | **6** | +5 |

## 🟢 Volume 1 — Boot OS & Entrypoint (6449b40)

| Critère | AVANT | APRÈS |
|---------|-------|-------|
| Garde-fou services | ❌ Aucun | ✅ Mode dégradé après 3 échecs consécutifs + message à l'écran |
| Verrou de boot | ❌ Crash = état indéterminé | ✅ `state/boot.lock` : orphelin (pid mort) détecté + nettoyé + reprise loggée |
| Journal de boot | ❌ | ✅ `D:\Gaia\logs\boot.log` horodaté (utf-8) |
| Arrêt propre | ❌ | ✅ `release_boot_lock()` au shutdown |

## 🟢 Volume 2 — gaia_common source unique (40ad1d7)

| Critère | AVANT | APRÈS |
|---------|-------|-------|
| Chemins en dur | ⚠️ 61+ `D:\Gaia` + 8 `C:\Users\sangoku` + 4 `F:\gaia` | ✅ **24 occurrences corrigées** dans 22 fichiers → `gc.cfg`/`GAIA_BASE` |
| Helper chemin | ❌ Chaque module inventait le sien | ✅ `gc.path(name)` : dérivé de GAIA_BASE, override `base_*` |
| Subprocess sûr | ⚠️ Risque UnicodeDecodeError 0x88 | ✅ `gc.run_cmd()` : utf-8 + errors=replace + TimeoutExpired→−1 (jamais d'exception) |

## 🟢 Volume 3 — Bus interne & IPC (9fd5aae)

| Critère | AVANT | APRÈS |
|---------|-------|-------|
| Format message | ❌ Informel | ✅ Standard `{id, type, payload, ts}` (`make_message`/`parse_message`) |
| Transport réseau | ❌ Aucun | ✅ `kernel/transport.py` NOUVEAU (464 l.) : HTTP stdlib, zéro dépendance |
| Heartbeat | ❌ | ✅ 5 s + détection de perte de lien (config via gc.cfg) |
| Fiabilité coupure | ❌ | ✅ Outbox persistée + replay après reconnexion + purge après ACK |

## 🟢 Volume 4 — NodeRegistry (75ea4ad)

| Critère | AVANT | APRÈS |
|---------|-------|-------|
| Nœuds configurés | ⚠️ 4 nœuds (interface-tactile, qdrant en réservation) | ✅ **2 nœuds exacts** : compute 10.0.0.1 + head 10.0.0.2 — 0 fantôme |
| Rôle POWER | `"power"` | ✅ `"compute"` (propagé trace.py + gaia.py) |
| Ping | ICMP basique | ✅ ICMP réel + méthode transport (`get_transport_if_exists()`) |
| Statut | partiel | ✅ Agrégat `{nodes, online, by_role, topology:"rj45_2nodes"}` |
| Persistance | ❌ | ✅ `state/nodes.json` atomique, rechargé au boot |

## 🟢 Volume 5 — Dispatcher Ga-ia (0968297)

| Critère | AVANT | APRÈS |
|---------|-------|-------|
| Routage par type | ⚠️ `target_node` implicite | ✅ `GAIA_TYPE_ROUTES` : IA→pc-puissance, capture→mini-pc |
| Priorités | ❌ Aucune | ✅ P0 (critique) avant P1 (normal), FIFO stable |
| Retry | ❌ | ✅ 3 tentatives + backoff (1s/2s/4s) + timeout par tâche |
| Tableau de bord | ❌ | ✅ `status()` : counts {pending/running/success/failed}, queue, priority_order |
| Rétrocompat | — | ✅ `dispatch_task(goal, preferred_node)` conservé |

## 🏗️ Impact architectural global

```
AVANT :  os.py → services ad-hoc → dicts informels → 4 nœuds flous → dispatch implicite
APRÈS :  os.py → kernel/boot (garde-fou + lock)
              → gaia_common (cfg/path/run_cmd uniques)
              → eventbus (messages standardisés)
              → transport (heartbeat + outbox/replay)
              → NodeRegistry (2 nœuds exacts + persistance)
              → Dispatcher (P0/P1 + routage + retry)
```

**Solidité gagnée :** 4 mécanismes absents avant (mode dégradé, outbox/replay, verrou de boot, retry/priorités) + 24 fuites de chemins éliminées + format de message unique sur tout le cluster + topologie réelle 2 nœuds.

## ✅ Vérifications (ad-hoc, exit 0)
- V1 : 14/14 — import, lock orphelin, garde-fou 3×, boot réel
- V2 : 5/5 — gc.cfg, gc.path, run_cmd utf-8, timeout normalisé
- V3 : 11/11 — bus 100 msgs, format JSON, heartbeat + replay
- V4 : 18/18 — 2 nœuds exacts, ping, status, persistance
- V5 : 9/9 — P0 avant P1, routage, retry, timeout, status
- Non-régression : `pytest tests/test_opal_plan.py` → 5 passed
