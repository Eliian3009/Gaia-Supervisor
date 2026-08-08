# 📊 GAIA AVANT / APRÈS — EXPLIQUÉ SIMPLEMENT (Palier I, Volumes 1-5)

> Comparatif basé sur les diffs git réels (6a11d96 → 0968297), 2026-08-07.
> Version "novice" : chaque ligne explique ce que ça change pour toi, sans jargon.

---

## 🏠 L'analogie pour tout comprendre

**Avant, Gaia était comme une maison** où chaque pièce faisait ce qu'elle voulait :
- les prises électriques étaient branchées n'importe où (chemins en dur)
- pas de verrou à la porte d'entrée (crash = désordre au redémarrage)
- les habitants se parlaient avec des notes manuscrites différentes (messages non standardisés)
- on croyait qu'il y avait 4 habitants, mais seulement 2 vivaient vraiment là

**Après, c'est une maison aux normes** : verrous, électricien, facteur, standard téléphonique, liste exacte des habitants.

---

## 🔢 Les chiffres en un coup d'œil

| | AVANT | APRÈS | Ça veut dire quoi ? |
|---|---|---|---|
| Lignes de code ajoutées | — | **1 517** | Tout le travail de solidification |
| Fichiers touchés | — | 36 | 36 fichiers améliorés |
| Mécanismes de fiabilité | 0 | **4** | 4 filets de sécurité qui n'existaient pas |
| Chemins en dur à corriger | 73 | **24 corrigés** | 24 fois où le code cherchait au mauvais endroit |
| Nœuds de la topologie | 4 (dont 2 fantômes) | **2 exacts** | Gaia sait enfin qui habite la maison |
| Vérifications automatisées | 0 | **57 checks** (5 tests) | 57 façons de prouver que ça marche |

---

## 🟢 VOLUME 1 — La porte d'entrée sécurisée (Boot)

| | AVANT | APRÈS |
|---|---|---|
| **Garde-fou** | ❌ Si un service plante, rien ne se passe, Gaia démarre en boitant | ✅ **Après 3 échecs, Gaia passe en "mode dégradé"** et te le dit clairement à l'écran |
| **Verrou de boot** | ❌ Un crash = au redémarrage, Gaia ne sait pas si elle avait fini | ✅ **Un verrou (`boot.lock`)** : si le PC a planté, Gaia détecte le verrou orphelin, le nettoie et reprend normalement |
| **Journal de boot** | ❌ Rien pour savoir ce qui s'est passé au démarrage | ✅ **Un carnet de bord** (`boot.log`) qui note tout, horodaté |
| **Arrêt propre** | ❌ Le verrou ne se fermait jamais | ✅ **Le verrou se libère proprement** quand Gaia s'arrête |

> 🎯 **Pour toi :** plus de démarrage "en boitant" silencieux, et si ça plante, Gaia s'en remet toute seule.

---

## 🟢 VOLUME 2 — L'électricien (gaia_common, source unique)

| | AVANT | APRÈS |
|---|---|---|
| **Chemins en dur** | ⚠️ 61+ endroits où le code disait "va chercher dans D:\Gaia..." en dur — si le dossier bouge, tout casse | ✅ **24 corrections** : le code demande maintenant le chemin à la **source unique** (`gc.cfg`) — on change 1 fichier, tout suit |
| **Helper chemin** | ❌ Chaque module inventait sa façon de trouver ses fichiers | ✅ **`gc.path()`** : une seule recette pour trouver n'importe quel dossier (modèles, logs, visages...) |
| **Lancement de commandes** | ⚠️ Certaines commandes plantaient avec des erreurs bizarres (UnicodeDecodeError 0x88) | ✅ **`gc.run_cmd()`** : toutes les commandes lancées proprement (utf-8 partout) + si une commande met trop de temps, timeout propre au lieu d'un blocage |

> 🎯 **Pour toi :** déplacer Gaia dans un autre dossier ne cassera plus 24 fichiers, et les commandes ne plantent plus sur des accents.

---

## 🟢 VOLUME 3 — Le standard téléphonique (Bus IPC)

| | AVANT | APRÈS |
|---|---|---|
| **Format des messages** | ❌ Chaque module parlait avec son propre format ("bonjour" vs "salut" vs "yo") | ✅ **Un format unique** `{id, type, payload, ts}` : tout le monde parle la même langue |
| **Transport réseau** | ❌ Rien : les 2 PC (Puissance + Mini-PC) ne pouvaient pas se parler | ✅ **Un nouveau module (`transport.py`, 464 lignes)** : un canal HTTP léger entre les 2 nœuds |
| **Heartbeat** | ❌ Si le Mini-PC tombait, personne ne le remarquait | ✅ **Un "pouls" toutes les 5 secondes** : si le lien tombe, Gaia le détecte |
| **File d'attente (outbox)** | ❌ Message envoyé pendant une coupure = perdu à jamais | ✅ **Les messages sont mis en attente** et **renvoyés automatiquement** quand le lien revient (comme un répondeur) |

> 🎯 **Pour toi :** les 2 PC se parlent enfin, et plus aucun message ne se perd dans une coupure réseau.

---

## 🟢 VOLUME 4 — Le recensement (NodeRegistry)

| | AVANT | APRÈS |
|---|---|---|
| **Liste des nœuds** | ⚠️ Gaia croyait avoir **4 habitants** : pc-puissance, mini-pc, interface-tactile (réservé) et qdrant (réservé) | ✅ **2 habitants exacts** : `pc-puissance` (10.0.0.1, le cerveau) + `mini-pc` (10.0.0.2, les yeux) — 0 fantôme |
| **Rôle du PC principal** | "power" (vague) | ✅ **"compute"** (clair : c'est lui qui calcule) — partout dans le code |
| **Ping** | ICMP basique | ✅ **Vérification réelle** : est-ce que l'autre PC répond ? (ICMP + méthode transport) |
| **Statut** | Partiel | ✅ **Une vue d'ensemble** : qui est en ligne, qui fait quoi, la topologie complète |
| **Mémoire des états** | ❌ Rien n'était retenu | ✅ **`state/nodes.json`** : Gaia se souvient de l'état des nœuds entre 2 démarrages |

> 🎯 **Pour toi :** Gaia sait exactement qui habite la maison (2 PC, pas 4), et surveille leur santé.

---

## 🟢 VOLUME 5 — Le chef d'équipe (Dispatcher)

| | AVANT | APRÈS |
|---|---|---|
| **Routage des tâches** | ⚠️ Les tâches partaient un peu au hasard | ✅ **Chaque tâche va au bon nœud** : réflexion IA → pc-puissance, capture caméra → mini-pc |
| **Priorités** | ❌ Tout le monde attendait pareil | ✅ **P0 (urgent) passe devant P1 (normal)** — comme un hôpital qui trie les urgences |
| **Réessais** | ❌ Une tâche qui rate = abandonnée | ✅ **3 tentatives avec attente progressive** (1s, 2s, 4s) — comme un appel téléphonique réessayé |
| **Timeout** | ❌ Une tâche qui traîne bloque tout | ✅ **Chaque tâche a un temps max** : si elle dépasse, elle échoue proprement |
| **Tableau de bord** | ❌ Impossible de voir où en sont les tâches | ✅ **`status()`** : combien en attente, en cours, réussies, échouées |

> 🎯 **Pour toi :** les tâches urgentes passent en premier, les ratées sont réessayées, et tu peux voir l'état de tout.

---

## 🏗️ Le plan de la maison avant / après

```
AVANT :  Entrée → pièces au hasard → notes manuscrites → 4 habitants imaginaires → pas de chef

APRÈS :  Entrée sécurisée (verrou + carnet de bord)
              → électricien central (chemins uniques)
              → standard téléphonique (messages standard + répondeur)
              → recensement (2 habitants exacts)
              → chef d'équipe (priorités + réessais)
```

---

## ✅ La preuve que ça marche (57 vérifications, exit 0)

| Volume | Vérifications | Ce qui a été testé |
|--------|---------------|--------------------|
| V1 Boot | 14/14 | import OK, verrou orphelin détecté, garde-fou 3 échecs, démarrage réel |
| V2 gaia_common | 5/5 | config lue, chemins dérivés, commandes utf-8, timeout propre |
| V3 IPC | 11/11 | 100 messages passés, format JSON validé, coupure+replay |
| V4 Nodes | 18/18 | 2 nœuds exacts, ping, statut, persistance |
| V5 Dispatcher | 9/9 | P0 avant P1, routage correct, retry, timeout |
| Non-régression | 5 passed | les tests existants ne cassent pas |

---

**En une phrase :** Avant, Gaia était une maison fragile et désorganisée ; après 5 volumes, c'est une maison sécurisée, standardisée, qui se connaît elle-même et ne perd plus rien.
