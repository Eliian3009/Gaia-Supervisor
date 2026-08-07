# VOLLET I — FONDATIONS & KERNEL (Volumes 1–10)

> Roadmap développement Gaia-Supervisor — palier 1/10
> Objectif : un noyau robuste, configurable, reproductible et sans chemins en dur.

---

## Volume 1 — Boot OS & Entrypoint ✅ FAIT
**Objectif :** garantir un démarrage déterministe et une reprise après crash.

**Actions :**
- Auditer `os.py` (boot_os) : ordre d'init explicite (config → services → bus → UI)
- Ajouter un garde-fou : si un service critique échoue 3×, mode dégradé + log
- Implémenter une reprise : détection d'un état `state/boot.lock` orphelin → réparation auto
- Journal de boot horodaté dans `D:\Gaia\logs\boot.log`

**Fichiers :** `os.py`, `boot/`, `state/`
**Test :** `python os.py --dry-run` puis boot réel ; exit 0 sans stacktrace
**Critère :** démarrage < 30 s, reprise après kill -9 du process

---

## Volume 2 — gaia_common source unique ✅ FAIT
**Objectif :** une seule source de vérité pour config, logs et helpers.

**Actions :**
- Consolider `core/gaia_common.py` : `gc.cfg()` (lecture gaia.json), `gc.ok/err`, `gc.log_event`
- Remplacer tout chemin/port/IP en dur par `gc.cfg("base_*")` + `GAIA_BASE`
- Ajouter des helpers subprocess avec `encoding='utf-8', errors='replace'` par défaut
- Tests unitaires sur `gc.cfg` avec un gaia.json de test

**Fichiers :** `core/gaia_common.py`, `bootstrap.py`, `config/`
**Test :** pytest sur `gaia_common` — 100 % de couverture des helpers
**Critère :** `grep -r "D:\\Gaia" --include="*.py"` = 0 résultat hors bootstrap

---

## Volume 3 — Bus interne & IPC ✅ FAIT
**Objectif :** communication fiable Puissance ↔ Mini-PC.

**Actions :**
- Définir un format de message JSON standardisé (id, type, payload, ts)
- Implémenter un bus local (file d'événements threading) + transport réseau (HTTP/WebSocket)
- Heartbeat 5 s entre nœuds avec détection de perte
- Replay des messages non traités après reconnexion

**Fichiers :** `core/bus.py`, `core/transport.py`
**Test :** 2 nœuds simulés, 1000 messages, 0 perte
**Critère :** latence < 100 ms, perte de lien → reconnexion auto < 10 s

---

## Volume 4 — Registre de nœuds (NodeRegistry) ✅ FAIT
**Objectif :** topologie exacte des 2 nœuds physiques.

**Actions :**
- `NodeRegistry` : Puissance (10.0.0.1, role=compute) + Mini-PC (10.0.0.2, role=head)
- Suppression définitive de `vm-gaia` de toute référence
- API : lister, ping, statut (alive/dead), capacité (gpu/ram)
- Persistance de l'état dans `state/nodes.json`

**Fichiers :** `core/nodes.py`, `devices.py`
**Test :** `registry.ping("mini-pc")` → alive
**Critère :** 2 nœuds exacts, 0 entrée fantôme

---

## Volume 5 — Dispatcher Ga-ia ✅ FAIT
**Objectif :** router les tâches au bon nœud.

**Actions :**
- Règles : IA/LLM → Puissance ; capture/face/présence → Mini-PC
- File d'attente avec priorités (P0 critique, P1 normal)
- Timeout par tâche + retry avec backoff
- Tableau de bord d'état (queue, en-cours, échecs)

**Fichiers :** `core/dispatcher.py`, `supervisor.py`
**Test :** 50 tâches mixtes, routage correct 100 %
**Critère :** taux de succès > 95 %, 0 tâche perdue

---

## Volume 6 — Gestionnaire de services ✅ FAIT
**Objectif :** cycle de vie propre des services/threads.

**Actions :**
- Wrapper `Service` : start/stop/status, join avec timeout
- Superviser les enfants (os.py ALIVE), redémarrage auto si mort
- Interdire les threads non rejoinables (audit des daemon threads)
- Shutdown gracieux : SIGTERM → stop services → flush logs

**Fichiers :** `core/service.py`, `kernel/`
**Test :** start/stop 10 services, 0 thread orphelin
**Critère :** shutdown < 5 s, exit propre

---

## Volume 7 — Persistance d'état ✅ FAIT
**Objectif :** état fiable et reproductible.

**Actions :**
- Normaliser `state/` : fichiers JSON atomiques (write-temp + rename)
- Versionner le schéma d'état (migration auto si ancien)
- Checkpoint périodique + snapshot de reprise
- Protection contre corruption (validation au load)

**Fichiers :** `state/`, `core/state.py`
**Test :** kill pendant écriture → état intact au reload
**Critère :** 0 corruption, reprise < 2 s

---

## Volume 8 — Logging unifié ✅ FAIT
**Objectif :** logs exploitables partout.

**Actions :**
- Logger central `D:\Gaia\logs\gaia.log` (rotation 10 Mo × 5)
- Format JSON : ts, niveau, module, message, contexte
- `encoding='utf-8'` sur tous les subprocess (évite UnicodeDecodeError 0x88)
- Niveau configurable via `gc.cfg("log_level")`

**Fichiers :** `core/logger.py`, tous les modules
**Test :** `ffmpeg`, `ping`, `arp` lancés via subprocess → logs propres
**Critère :** 0 UnicodeDecodeError, rotation fonctionnelle

---

## Volume 9 — Config gaia.json centralisée ✅ FAIT
**Objectif :** zéro valeur en dur dans le code.

**Actions :**
- Schéma JSON validé (defaults + override utilisateur)
- `gc.cfg("server_port", 8001)` — pas de `http://127.0.0.1:8001` en dur
- Ports/Ip/chemins tous dans `D:\Gaia\config\gaia.json`
- Validation au boot : chemins existants, ports libres

**Fichiers :** `config/gaia.json`, `core/gaia_common.py`
**Test :** modifier le port dans gaia.json → effet sans toucher au code
**Critère :** `grep -rn "127.0.0.1\|8001\|10.0.0" --include="*.py"` = 0 hors gc.cfg

---

## Volume 10 — Packaging du noyau & tests de boot ✅ FAIT
**Objectif :** noyau empaquetable et testé.

**Actions :**
- Structure `gaia_core` importable (bootstrap sys.path idempotent)
- Suite de tests boot : config → bus → registry → dispatcher
- Smoke test 60 s : tout démarre, tout s'arrête proprement
- Script `Lancer-Tests-GUI.bat` étendu au noyau

**Fichiers :** `bootstrap.py`, `tests/`, `smoke_test.py`
**Test :** `python smoke_test.py` → exit 0
**Critère :** suite verte, build noyau < 2 min

---

**Validation palier I :** ✅ COMPLET — les 10 volumes sont FAIT
(boot propre + 0 chemin en dur + communication 2 nœuds OK).

### Statut des volumes (palier I)

| Volume | Statut | Preuve |
|---|---|---|
| V1 Boot OS & Entrypoint | ✅ FAIT | `kernel/boot.py` (boot_os, garde-fou 3×, boot.lock, journal) |
| V2 gaia_common source unique | ✅ FAIT | `core/gaia_common.py` (cfg/ok/err/log_event) + `bootstrap.py` |
| V3 Bus interne & IPC | ✅ FAIT | `kernel/eventbus.py`, `kernel/transport.py`, `kernel/ipc.py` |
| V4 Registre de nœuds | ✅ FAIT | `kernel/node.py` (NodeRegistry) |
| V5 Dispatcher Ga-ia | ✅ FAIT | `kernel/router.py` + `kernel/gaia.py` (priorités P0/P1, routage) |
| V6 Gestionnaire de services | ✅ FAIT | `kernel/service.py` (supervisor, budget shutdown 5 s, threads rejoinables) |
| V7 Persistance d'état | ✅ FAIT | `core/state_store.py` (écriture atomique) |
| V8 Logging unifié | ✅ FAIT | `core/logger.py` (JSON rotatif) + subprocess utf-8 |
| V9 Config gaia.json centralisée | ✅ FAIT | `core/gaia_common.py` (validate_config, zéro valeur en dur) |
| V10 Packaging & tests de boot | ✅ FAIT | `kernel/selftest.py`, `smoke_test.py --boot`, `tests/test_boot_chain.py` |

**Ligne de statut (V10, clôture du palier) :** `python -m kernel.selftest`
→ `KERNEL SELFTEST: OK (8 checks)` · `python smoke_test.py --boot` → exit 0 ·
`bootstrap.py` idempotent (2 appels, sys.path sans doublon) ·
`Lancer-Tests-GUI.bat` étendu au selftest noyau.
