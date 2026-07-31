# PHASE B — Lot P0 (supervision, a valider)

**17 fichiers** signales avec violations 'en dur' par Nemotron Ultra.
Aucun ecrase automatique. Pour chaque fichier : `python apply_review.py --file <f> --apply` (apres lecture du diff).

## apps/__init__.py
- Resume : Le fichier `apps/__init__.py` ne contient qu'une docstring de package, sans code exécutable, imports, ni configuration. Il est déjà correct et conforme (pas de chemins/IP/ports en dur, pas de logique). Je le remets tel quel.

## apps/registry.py
- Resume : Le fichier définit un registre d'applications statique (20 apps, 6 familles) avec des références d'outils vers le ToolRegistry. Problèmes identifiés :

## boot/__init__.py
- Resume : Ce fichier boot initialise `sys.path` pour permettre les imports du projet. Problèmes identifiés : (1) pas de vérification d'existence des dossiers, (2) déduplication fragile (chemins non normalisés), (3) insertion en position 0 qui masque les packages système, (4) absence de logs, (5) commentaire "

## boot/gaia.py
- Resume : Le fichier présente plusieurs problèmes : manipulation de `sys.path` en dur (anti-pattern), absence de gestion d'erreurs dans `on_start`/`on_stop`, pas de logging, pas de type hints, et l'enregistrement IPC se fait après le démarrage de Gaia (si l'enregistrement échoue, Gaia tourne sans être accessi

## core/env_guard.py
- Resume : Le code présente plusieurs violations critiques : chemins en dur (D:\Gaia\.venv), sys.exit() dans une fonction bibliothèque, print au lieu de logging, comparaison de chemins fragile (startswith), pas d'intégration config (gaia_common.cfg), et pas de type hints. La logique de détection de pollution P

## core/future_stubs.py
- Resume : Le fichier contient des imports inutilisés (`os`, `json`, `time`), une constante `BASE_GAIA` en dur (violant la règle de config unique via `gaia_common.cfg`) et pas de type hints. L'API publique (`info`, `status`, `STUBS`) est conservée intacte.

## core/gaia_common.py
- Resume : Le fichier est globalement bien structuré mais présente plusieurs problèmes critiques : (1) `load_cfg()` relit le fichier à chaque appel de `cfg()` → performance désastreuse ; (2) `post_json`/`get_json` sans gestion d'erreur → exceptions non gérées ; (3) `parse_json` regex gourmande + remplacement q

## core/learning_log.py
- Resume : Le fichier viole la règle "aucun chemin en dur" (BASE_GAIA codé en dur), importe `memory_store` dans une fonction, a une regex imparfaite pour "oubliée", lit tout le fichier en mémoire pour `list_recent`, et gère les erreurs trop silencieusement. Je corrige : config via `gaia_common.cfg`, import mod

## core/prompt_proxy.py
- Resume : Le fichier viole plusieurs règles critiques : IP/chemin en dur (10.0.0.2, D:\Gaia), pas de config centralisée via `gaia_common.cfg`, HTTP bloquant (`urllib`), imports dans les fonctions, gestion d'erreurs trop large, pas de logging, pas de retry. Je corrige tout en gardant l'API publique (`draft`, `

## core/rag_judge.py
- Resume : Le code est fonctionnel mais présente plusieurs problèmes : (1) tous les seuils et poids sont en dur (violant la norme "source unique de config via gaia_common.cfg"), (2) la tokenisation inclut `_` et ne filtre pas bien les nombres, (3) `isdigit()` ne capture pas les nombres signés/décimaux, (4) abs

## core/routers/__init__.py
- Resume : Le fichier est déjà correct et minimal. Il suit les conventions Python standards pour un package `__init__.py` : imports relatifs explicites, `__all__` défini, pas de logique métier, pas de configuration en dur.

## core/skills.py
- Resume : Le code présente plusieurs problèmes : chemin en dur "skills" dans `apply_skill` (violant la règle "source unique de config via gaia_common.cfg"), vulnérabilité path traversal sur le paramètre `name`, absence de gestion des noms avec extension, doublons possibles dans `load_skills` si .md et .txt co

## deploy_exe.py
- Resume : Le fichier contient des chemins en dur (violant la règle "source unique de config via gaia_common.cfg"), pas de logging, gestion d'erreurs fragile, et une commande PowerShell sensible aux espaces/caractères spéciaux. Je corrige : chargement config centralisé, logging structuré, chemins résolus via c

## gaia_chat.py
- Resume : (voir rapport)

## kernel/audit.py
- Resume : Le code a plusieurs problèmes critiques : (1) violation de la norme "source unique de config via gaia_common.cfg" avec des chemins/listes en dur (TOMBSTONES, required files), (2) `check_dangling_refs` ne traite pas les liens markdown `[label](file.md)` malgré la docstring, (3) `check_vocab_uncovered

## kernel/gaia.py
- Resume : Le code présente plusieurs problèmes critiques : IPs/ports en dur (violant la règle "source unique de config via gaia_common.cfg"), construction du prompt système fragile (suppose 3 nœuds dans un ordre fixe), absence de thread-safety sur l'historique et les tâches, imports dans les boucles, health_c

## kernel/node.py
- Resume : Le code présente plusieurs problèmes critiques : IPs/ports en dur (violant la règle "source unique de config via gaia_common.cfg"), ping Windows-only, bug dans `reset_node_registry` (`registry` non défini), import `urllib` dans la méthode, absence de gestion d'erreurs dans la boucle de découverte, e
