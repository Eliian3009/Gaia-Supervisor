# Guide novice — Interface minimaliste Gaia-Opal

**Version :** v1.2.0-opal · **Août 2026**  
**Pour qui ?** Toute personne qui veut utiliser Ga-ia **sans connaître le code**, en parlant naturellement en français.

> **Version HTML (recommandée) :** [guide-novice-minimal.html](guide-novice-minimal.html) — captures intégrées, navigation par sommaire.

> Ce guide décrit l'interface **actuelle** : chat unique, 7 agents spécialisés, centre d'intelligence 🧠, 24 modules en mode expert.  
> L'ancienne interface « ambiances + accès rapide » (`NoviceHome`) est conservée dans le code mais **n'est plus l'écran d'accueil**.

---

## Sommaire

1. [Premier lancement](#1--premier-lancement)
2. [L'écran d'accueil (mode simple)](#2--lécran-daccueil-mode-simple)
3. [Parler à Ga-ia](#3--parler-à-ga-ia)
4. [Les 7 agents spécialisés](#4--les-7-agents-spécialisés)
5. [Centre d'intelligence 🧠](#5--centre-dintelligence-)
6. [Caméra et micro](#6--caméra-et-micro)
7. [Mode autonome (Autopilot)](#7--mode-autonome-autopilot)
8. [Passer en mode expert](#8--passer-en-mode-expert)
9. [Les 24 modules — que fait chacun ?](#9--les-24-modules--que-fait-chacun-)
10. [Commandes utiles dans le chat](#10--commandes-utiles-dans-le-chat)
11. [Exemples de phrases au quotidien](#11--exemples-de-phrases-au-quotidien)
12. [Sécurité Trust=0](#12--sécurité-trust0)
13. [Dépannage rapide](#13--dépannage-rapide)

---

## 1 — Premier lancement

### Installation (Windows)

| Étape | Action |
|-------|--------|
| 1 | Double-cliquez sur **`Install-Gaia.bat`** (une seule fois) |
| 2 | Attendez la fin : Python, PyQt6, Ollama et FFmpeg sont installés |
| 3 | Lancez **`Lancer-GaiaOpal.bat`** ou **`Lancer-GaiaOpal-Mode-Simple.bat`** |

### Ce qui se passe au démarrage

1. Gaia-OS charge sa configuration (`GAIA_BASE`)
2. Le noyau démarre (services locaux, registre d'outils)
3. La fenêtre **Gaia-Opal** s'ouvre en **mode simple** — un grand chat avec Ga-ia

**Prérequis optionnels :** [Ollama](https://ollama.com) sur `http://127.0.0.1:11434` améliore les réponses en langage naturel. Sans Ollama, les **intentions NL** (wifi, agenda, savoir…) fonctionnent quand même.

---

## 2 — L'écran d'accueil (mode simple)

```
┌─────────────────────────────────────────────────────────────────────┐
│  Ga-ia  v1.2.0   [✨][🧠][🎨][⚙][👁][📅][🚀]   🧠  Auto ☐  Expert  │
│  Agent : Ga-ia (auto)                                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│   [bulles de chat — Vous / Ga-ia / Action / Savoir / Erreur]        │
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│  [Scanne le wifi] [Mon agenda] [Cherche dans le savoir] …           │
│  ┌──────────────────────────────────────────────────────┐  [→]      │
│  │ Demandez n'importe quoi en langage courant…          │           │
│  └──────────────────────────────────────────────────────┘           │
│  [Caméra] [Micro] [niveau audio]                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Zones principales

| Zone | Rôle |
|------|------|
| **En-tête** | Nom Ga-ia, version, **chips agents**, bouton 🧠 savoir, **Auto** (Autopilot), bascule **Expert** |
| **Barre agent** | Indique l'agent actif (ex. « Agent : Savoir ») |
| **Chat** | Historique des échanges — bulles colorées par type |
| **Suggestions** | Phrases prêtes à cliquer — remplissent l'input ou envoient directement |
| **Champ de saisie** | Votre message + bouton **→** pour envoyer |
| **Barre média** | Caméra et micro en bas de fenêtre |

### Types de bulles

| Bulle | Couleur / libellé | Signification |
|-------|-------------------|---------------|
| **Vous** | Accent cuivre | Votre message |
| **Ga-ia** | Vert doux | Réponse de l'assistant |
| **Action** | Doré | Résultat d'un outil exécuté (wifi, agenda…) |
| **Savoir** | Violet | Réponse liée au centre d'intelligence |
| **…** | Gris | Réflexion en cours ou routage vers un agent |
| **Erreur** | Rouge | Problème technique — relisez le message |

### Thème par défaut : Gaia Minimal

Interface sombre, accents cuivre, coins arrondis. Vous pouvez changer de thème en **mode expert** (bouton thème en bas de la sidebar). Neuf thèmes disponibles dont Orange Rouille.

---

## 3 — Parler à Ga-ia

### Règle d'or

**Écrivez comme à un collègue.** Pas besoin de syntaxe spéciale.

| ✅ Bon | ❌ Inutile |
|--------|-----------|
| « Scanne le wifi » | `!wifi_scan` (réservé aux experts) |
| « Ajoute au savoir que le code Wi-Fi invité est sur le frigo » | commandes SQL |
| « Montre mon agenda » | ouvrir manuellement l'app Agenda |

### Comment ça marche (simplifié)

1. Vous envoyez une phrase
2. Ga-ia détecte l'**intention** (agenda, réseau, savoir, image…)
3. Si une intention correspond → **outil local** exécuté → bulle **Action** + réponse
4. Sinon → **Ollama** (si disponible) répond ou appelle un outil via function-calling
5. Si un module expert est pertinent → la fenêtre peut **ouvrir ce panneau** automatiquement

### Suggestions intégrées

Ces boutons sont sous le chat :

- **Scanne le wifi** — liste les réseaux à proximité
- **Mon agenda** — affiche vos tâches
- **Cherche dans le savoir** — ouvre une recherche (complétez la question)
- **Ajoute au savoir que…** — prépare une mémorisation (complétez le fait)
- **Diagnostic système** — état santé / cluster

---

## 4 — Les 7 agents spécialisés

En haut de l'écran, des **icônes** représentent des experts. Par défaut, **✨ Ga-ia (auto)** route tout seul.

| Icône | Agent | Quand l'utiliser | Exemples de demandes |
|-------|-------|------------------|----------------------|
| ✨ | **Ga-ia** (auto) | Usage général — recommandé | Toute phrase ; Ga-ia choisit l'expert |
| 🧠 | **Savoir** | Mémoire, documents, notes | « Retiens que… », « Cherche dans le savoir… » |
| 🎨 | **Création** | Images, 3D, rêves | « Génère une image de… », « Fais un rêve » |
| ⚙ | **Système** | Réseau, diagnostic | « Scanne le wifi », « Diagnostic système » |
| 👁 | **Vision** | Caméras, visages | « Liste les caméras », « Reconnais mon visage » |
| 📅 | **Quotidien** | Agenda, mail, maison | « Mon agenda », « Rédige un mail » |
| 🚀 | **Ops** | Autopilot, deploy, code | « Autopilot on », « Cherche repo GitHub » |

**Astuce :** cliquez sur un agent **avant** d'envoyer votre message pour forcer ce domaine. En mode auto, une bulle grise « → Agent … » indique le routage détecté.

Guide détaillé : [`docs/AGENTS-SPECIALISES.md`](../AGENTS-SPECIALISES.md)

---

## 5 — Centre d'intelligence 🧠

Le savoir Gaia regroupe **faits mémorisés**, **documents indexés** et **fichiers importés** — le tout **100 % local**.

### Ouvrir le panneau

Cliquez sur **🧠** dans l'en-tête. Un panneau latéral s'ouvre à droite.

### Actions disponibles

| Action | Bouton / chat | Effet |
|--------|---------------|-------|
| **Ajouter** | Zone texte + « Ajouter » | Enregistre un fait ou une note (fichier dans `knowledge_ingest/`) |
| **Indexer tout** | « Indexer tout » | Réindexe documents + vault pour la recherche |
| **Rechercher** | Champ + 🔍 | Cherche dans mémoire, vault et RAG |
| **Stats** | En haut du panneau | Nombre de docs, faits, chunks |

### Depuis le chat (sans ouvrir le panneau)

| Phrase | Effet |
|--------|-------|
| « Ajoute au savoir que le PIN Wi-Fi est 1234 » | Mémorise le fait |
| « Retiens que la réunion est mardi 14h » | Idem |
| « Cherche dans le savoir : procédure backup » | Recherche unifiée |
| « Indexe le savoir » | Lance l'indexation |
| « État du savoir » | Affiche les statistiques |

Guide complet : [`docs/KNOWLEDGE.md`](../KNOWLEDGE.md)

---

## 6 — Caméra et micro

En **bas** de la fenêtre mode simple, la **barre média** propose :

- **Caméra** — aperçu live (si webcam disponible ; sinon message SIM)
- **Micro** — niveau sonore / écoute locale

En mode SIM (pas de matériel), Gaia simule les réponses — utile pour tester sans périphérique.

Pour la reconnaissance faciale avancée : passez en **mode expert → Vision**.

---

## 7 — Mode autonome (Autopilot)

Le toggle **Auto** dans l'en-tête active l'**Autopilot** — une file d'objectifs que Gaia traite de façon autonome.

| État | Comportement |
|------|--------------|
| **Auto OFF** (défaut) | Chaque action sensible demande confirmation ou passe par les panneaux Trust=0 |
| **Auto ON** | Gaia peut enchaîner des objectifs (`goal …`) selon la politique Autopilot |

**Recommandation novice :** laissez **Auto désactivé** jusqu'à ce que vous compreniez bien les modules concernés (Deploy, Fleet, Mail…).

Commandes chat : `autopilot on`, `autopilot off`, `autopilot kill`, `goal <texte>`

---

## 8 — Passer en mode expert

Cliquez sur **Expert** (coin supérieur droit). L'interface passe à **3 colonnes** :

```
┌──────────────┬────────────────────────────┬──────────────┐
│  Sidebar     │  Panneau actif (module)    │  État live   │
│  5 groupes   │  Titre + actions + résultat│  CPU, Wi-Fi  │
│  24 apps     │  Vue simple ou complète    │  Créations   │
└──────────────┴────────────────────────────┴──────────────┘
```

### Les 5 groupes de la sidebar

| Groupe | Modules |
|--------|---------|
| 💬 **Parler & Créer** | Chat, Rêves, 3D, Voix, **Images** |
| 📅 **Quotidien** | Agenda, Courriel, Fichiers, **Savoir**, Réseau |
| 🏠 **Environnement** | Maison, Sense, World, Vision |
| 🚀 **Agent & Ops** | Autopilot, Skills, Fleet, Deploy |
| 🔧 **Technique** | Terminal, Code Graph, Santé, GitHub, **Unreal** |

Chaque panneau propose :

- **Actions** en gros boutons (vue simple, défaut)
- **Résultat** en français lisible
- **Détails techniques** repliables (JSON)

Revenir au chat minimal : basculez vers **Simple** — vous retrouvez `GaiaMinimalShell`.

---

## 9 — Les 24 modules — que fait chacun ?

| Module | En une phrase | Mode simple (chat) | Mode expert |
|--------|---------------|-------------------|-------------|
| **Cube** | Accueil chat | ✅ Écran par défaut | Masqué |
| **Chat** | Conversation Ollama + outils | Via le chat minimal | Panneau modèle dédié |
| **Agenda** | Tâches et rappels | « Mon agenda », « Ajoute… » | Liste + formulaire |
| **Courriel** | Brouillons Trust=0 | « Rédige un mail » | Éditeur + confirmation envoi |
| **Fichiers** | RAG sur vos documents | « Cherche dans mes docs » | Index + recherche |
| **Savoir** | Centre d'intelligence | 🧠 panneau + NL savoir | Panneau expert complet |
| **Réseau** | Wi-Fi / Bluetooth | « Scanne le wifi » | Scan + connexion |
| **Rêves** | Texte onirique + illustration | « Fais un rêve » | Rêver / Illustrer |
| **Images** | Génération locale qualité | « Génère une image de… » | Presets, seed, résolution |
| **3D** | Modèles STL | « Objet 3D : une tasse » | Génération STL |
| **Voix** | Synthèse vocale | « Dis bonjour » | Texte → parole |
| **Maison** | Domotique locale | « Liste domotique » | Appareils on/off |
| **Sense** | Présence (RuView SIM) | « Y a-t-il quelqu'un ? » | Présence pièce |
| **World** | Brief actualités SIM | « Brief monde » | Catégories + brief |
| **Vision** | Caméras + visages | « Liste les caméras » | Live + seuil facial |
| **Autopilot** | File d'objectifs | Toggle Auto | File + politique |
| **Skills** | Règles SKILL.md | « Liste les skills » | Catalogue |
| **Fleet** | Agents Orca parallèles | Avancé | Spawn multi-goals |
| **Deploy** | Déploiement SIM | IT | Enqueue deploy |
| **Terminal** | Outils bruts | `!nom_outil` | Appel direct registre |
| **Code Graph** | Impact code | « Impact du module X » | Graphe dépendances |
| **Santé** | Diagnostic machine | « Diagnostic système » | CPU, disque, services |
| **GitHub** | Recherche repos | « Cherche repo python asyncio » | Recherche + métadonnées |
| **Unreal** | UE5 × Hermes | « Statut Unreal » | Génération C++, build Trust=0 |

Référence complète : [`docs/APPS.md`](../APPS.md)

---

## 10 — Commandes utiles dans le chat

Tapez ces mots-clés directement :

| Commande | Effet |
|----------|-------|
| `help` | Aide complète |
| `intentions` | Liste des phrases reconnues par module |
| `tools` | Catalogue des outils locaux |
| `skills` | Skills Agent disponibles |
| `status` / `cluster` | État du cluster Gaia (2 nœuds RJ45) |
| `adhd on` / `adhd off` | Style de réponse ADHD |
| `autopilot on/off/kill` | Contrôle Autopilot |
| `goal <texte>` | Ajoute un objectif Autopilot |

---

## 11 — Exemples de phrases au quotidien

### Maison & quotidien

- « Quel est mon agenda aujourd'hui ? »
- « Ajoute à l'agenda : courses à 18h »
- « Rédige un mail à Marie pour confirmer le rendez-vous »
- « Liste la domotique »
- « Allume la lumière du salon » *(confirmation si configuré)*

### Réseau & système

- « Scanne le wifi »
- « Statut bluetooth »
- « Diagnostic système »
- « État du cluster »

### Savoir & documents

- « Ajoute au savoir que le mot de passe invité est sur le frigo »
- « Cherche dans le savoir : procédure sauvegarde »
- « Indexe mes documents »
- « Cherche budget dans mes fichiers »

### Création

- « Génère une image d'un coucher de soleil sur la mer »
- « Fais un rêve sur les étoiles »
- « Illustre le dernier rêve »
- « Objet 3D : un vase minimaliste »

### Vision

- « Liste les caméras »
- « Montre ma caméra »
- « Y a-t-il quelqu'un dans le salon ? » *(Sense)*

### Développement / IT *(mode expert recommandé)*

- « Cherche repo github fastapi »
- « Statut Unreal »
- « Impact code du module network »

---

## 12 — Sécurité Trust=0

Gaia-Opal est conçu pour **ne jamais agir à votre place** sur les opérations sensibles sans validation :

| Action | Comportement |
|--------|--------------|
| Envoi d'email | Brouillon → **vous confirmez** dans le panneau Courriel |
| Connexion Wi-Fi | Scan → **vous choisissez** le réseau |
| Écriture fichier Unreal | Génération → revue → **bouton Valider & écrire** |
| Deploy / Fleet | Autopilot ou confirmation explicite |
| Chat brut | Refuse `force`, `confirm_send`, suppressions mail |

Détail : [`docs/TRUST-AND-SECURITY.md`](../TRUST-AND-SECURITY.md)

---

## 13 — Dépannage rapide

| Problème | Solution |
|----------|----------|
| Fenêtre ne s'ouvre pas | Relancez `Install-Gaia.bat` ; vérifiez Python 3.11 + PyQt6 |
| Réponses vides ou lentes | Démarrez Ollama : `Lancer-GaiaOpal-Avec-Ollama.bat` |
| « SIM » partout | Normal sans matériel — Wi-Fi/BT/caméra simulés |
| Savoir vide après ajout | Cliquez **Indexer tout** dans 🧠 |
| Retour mode simple | Bascule **Simple** en haut à droite |
| Réinitialiser le mode UI | `Reset-UI-Mode-Simple.bat` |

---

## Aller plus loin

| Document | Contenu |
|----------|---------|
| [GETTING-STARTED.md](../GETTING-STARTED.md) | Installation détaillée |
| [APPS.md](../APPS.md) | Les 24 applications |
| [AGENTS-SPECIALISES.md](../AGENTS-SPECIALISES.md) | Les 7 agents en détail |
| [KNOWLEDGE.md](../KNOWLEDGE.md) | Centre d'intelligence |
| [COMPAGNON-VIVANT.md](../COMPAGNON-VIVANT.md) | Ambiances legacy (référence) |
| [TRUST-AND-SECURITY.md](../TRUST-AND-SECURITY.md) | Sécurité |

**Captures interface minimaliste :** `docs/validation/screenshots/minimal-ui/` (générer avec `python scripts/capture_minimal_ui.py`)
