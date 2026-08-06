# Gaia-Opal — Guide utilisateur par module

**Version :** 1.2.0-opal · **21 applications** · **Offline-first** · **Trust=0 par défaut**

Ce guide décrit ce que vous voyez, ce que vous pouvez faire, et la logique de fonctionnement de chaque module — du point de vue utilisateur.

> **Nouveau v1.2 :** deux modes d'usage · ergonomie simplifiée · compagnon vivant.  
> **PDF recommandé :** [`Gaia-Opal-Presentation-Ergonomie.pdf`](exports/Gaia-Opal-Presentation-Ergonomie.pdf) — matrice + fiches par tier.  
> **Tutoriel illustré :** [`TUTO-FONCTIONNEMENT.md`](../tuto/TUTO-FONCTIONNEMENT.md)

---

## Deux modes d'interface

| Mode | Lancement | Expérience |
|------|-----------|------------|
| **Simple** (défaut) | `Lancer-GaiaOpal-Mode-Simple.bat` | Chat Ga-ia · ambiances · accès rapide 5 groupes |
| **Expert** | `Lancer-GaiaOpal-Mode-Expert.bat` | 21 modules · sidebar groupée · panneaux simplifiés |

```mermaid
flowchart LR
    subgraph Simple["Mode simple"]
        CH[Chat Ga-ia]
        VIB[Ambiances]
        QR[Accès rapide]
    end
    subgraph Expert["Mode expert"]
        SB[Sidebar 5 groupes]
        PN[Panneau module]
        ST[Status column]
    end
    CH -->|Mode expert| SB
    QR -->|1 clic| PN
```

### Niveaux ergonomiques (v1.2)

| Tier | Modules | Usage typique |
|------|---------|---------------|
| 🟢 Quotidien | Chat, Agenda, Fichiers, Voix, World, Cube | Chat ou 1–2 clics |
| 🎨 Créer | Rêves, 3D | Créativité |
| 📬 Communication | Courriel, Réseau | Confirmation Trust |
| 🏠 Maison | Domotique, Sense, Vision | Environnement |
| 🚀 Avancé | Autopilot, Skills, Fleet, Deploy | Autopilot conseillé |
| 🔧 Technique | Terminal, Code Graph, Santé, GitHub | IT / dev |

Source : `core/module_ergonomics.py` · PDF : `presentation-ergonomie.html`

---

## Vue d'ensemble (mode expert)

![Interface 3 colonnes](../tuto/screenshots/04-fenetre-mode-expert.png)

| Zone | Rôle |
|------|------|
| **Sidebar (gauche)** | Navigation vers les 21 apps, thème visuel, badge Autopilot |
| **Zone centrale** | Panneau actif du module sélectionné |
| **Aperçu (droite)** | Ressources système, cluster, Wi-Fi/BT, prévisualisation contextuelle |

![Cartographie des 21 modules](assets/gaia-opal-cartographie-21-modules.png)

### Principes transversaux

| Principe | Comportement utilisateur |
|----------|--------------------------|
| **Trust=0** | Aucune action dangereuse sans votre confirmation explicite |
| **Offline-first** | Tout fonctionne localement ; le cloud est opt-in |
| **Backends réels** | Wi-Fi, Bluetooth, déploiement, capteurs — matériel réel quand disponible |
| **Autopilot** | Seule voie pour les actions autonomes (deploy, fleet) — désactivé par défaut |

```mermaid
flowchart LR
    subgraph Shell["Gaia-Opal — Shell"]
        SB[Sidebar]
        CT[Zone centrale]
        PV[Aperçu]
    end
    SB -->|clic module| CT
    CT -->|preview_requested| PV
    CH[Chat Ga-ia] -->|intent détecté| SB
```

---

## Groupe 1 — Hub & Agent

### 🧊 Cube — Accueil mode simple

**À quoi ça sert :** Point d'entrée en **mode simple** — chat Ga-ia sans ouvrir les 21 modules.

**Ce que vous voyez :**
- Chat avec bulles Vous / Réflexion / Ga-ia / Action
- Barre d'**ambiances** compagnon vivant (11 styles)
- **Accès rapide** : 5 groupes pour ouvrir un module expert
- Panneau **caméra + micro** à droite

**Actions principales :**
- Parler naturellement à Ga-ia
- Choisir une ambiance → suggestions adaptées
- Cliquer un groupe rapide → bascule mode expert sur le module

**En mode expert :** le Cube affiche le dashboard 3D classique (6 faces, dock raccourcis).

---

### 🧊 Cube — Dashboard expert (mode expert uniquement)

**À quoi ça sert :** Point d'entrée visuel expert. Vue synthétique de votre environnement Gaia.

**Ce que vous voyez :**
- Cube cristallin 2.5D avec 6 faces (agenda, réseau, 3D, docs, santé, autopilot)
- Dock de raccourcis vers les modules principaux
- Données rafraîchies automatiquement toutes les 15 secondes

**Actions principales :**
- Cliquer sur une face ou un raccourci → ouvre le module correspondant
- Double-clic sur la scène → renommer le projet

```mermaid
flowchart TD
    A[Arrivée sur le Cube] --> B[Lire les 6 faces]
    B --> C{Action ?}
    C -->|Clic raccourci| D[Ouvre le module]
    C -->|Double-clic| E[Renommer projet]
    D --> F[Navigation sidebar]
```

**Trust=0 :** Lecture et navigation uniquement — aucune mutation.

---

### 💬 Chat — Conversation avec Ga-ia

**À quoi ça sert :** Parler naturellement à Ga-ia, votre compagnon local (Ollama).

**Ce que vous voyez :**
- Fil de conversation (bulles Toi / Ga-ia / Outil / Erreur)
- Sélecteur de modèle Ollama
- Champ de saisie + bouton Envoyer

**Actions principales :**
- Poser une question en langage naturel
- Commandes rapides : `tools`, `skills`, `scan wifi`, `goal …`
- Ga-ia peut basculer automatiquement vers le bon module

```mermaid
flowchart TD
    A[Saisir message] --> B[Ga-ia analyse]
    B --> C{Réponse ?}
    C -->|Texte| D[Bulle réponse]
    C -->|Outil| E[Exécution ToolRegistry]
    C -->|Intent module| F[Bascule vers l'app]
    E --> G[Aperçu colonne droite]
```

**Trust=0 :** Pas d'envoi mail, pas de connexion Wi-Fi, pas de deploy depuis le chat.

---

### 🚀 Autopilot — File d'objectifs autonome

**À quoi ça sert :** Déléguer des tâches à la boucle agent — **uniquement quand vous l'activez**.

**Ce que vous voyez :**
- État ON/OFF, policy, taille de la file
- Boutons : ON / OFF / Kill / Status / Audit
- Champ objectif + Enqueue / Tick
- Zone JSON brute pour le suivi

**Actions principales :**
1. Consulter l'état (OFF par défaut)
2. Enqueue un objectif OU activer ON
3. La boucle traite la file (Trust=1)
4. Kill-switch pour arrêt immédiat

```mermaid
stateDiagram-v2
    [*] --> OFF: Démarrage
    OFF --> ON: Bouton ON
    ON --> OFF: Bouton OFF
    ON --> OFF: Kill-switch
    OFF --> ON: Policy autonomous
    note right of ON: Trust=1 — mutations autorisées
    note right of OFF: Trust=0 — mode interactif
```

**Trust=0 → Trust=1 :** OFF = interactif sûr. ON = autonomie (deploy, fleet, etc.).

---

### 🧩 Skills — Hub Agent Skills

**À quoi ça sert :** Parcourir et rechercher les compétences spécialisées de Ga-ia.

**Ce que vous voyez :**
- Liste des skills disponibles
- Détail du corps SKILL.md sélectionné
- Mode ADHD (sync avec le chat)

**Actions principales :**
1. Lister toutes les skills
2. Matcher une requête (recherche sémantique)
3. Lire le détail d'une skill
4. Activer/désactiver le mode ADHD

**Trust=0 :** Consultation uniquement — pas d'exécution directe.

---

### ⚙ Terminal — Appel direct ToolRegistry

**À quoi ça sert :** Interface technique pour appeler n'importe quel outil du registre.

**Ce que vous voyez :**
- Champ nom d'outil
- Arguments JSON
- Bouton Exécuter + sortie JSON

**Actions principales :**
1. Saisir `nom_outil` + `{"arg": "valeur"}`
2. Exécuter
3. Lire le résultat brut

**Trust=0 :** Outils bloqués : `confirm_send`, `wifi_connect`, `openship_deploy`, `orca_spawn`, etc.

---

## Groupe 2 — Dev & Déploiement

### 🕸 Code Graph — Impact radius code

**À quoi ça sert :** Comprendre l'impact d'un changement de code avant de modifier.

**Ce que vous voyez :**
- Champ fichiers cibles (séparés par virgules)
- Boutons : Build / Impact / Context / Minimal
- Sortie JSON + résumé backend

**Parcours utilisateur :**
1. Saisir les fichiers concernés
2. **Build** → indexer le graphe
3. **Impact** → voir le rayon d'effet
4. **Context** → contexte pour review

**Trust=0 :** Analyse locale, aucune modification du code.

---

### 📦 Deploy — Déploiement Openship

**À quoi ça sert :** Déployer un projet vers une cible distante (SSH/rsync réel).

**Ce que vous voyez :**
- Bannière « deploy mutatif via Autopilot »
- Champ projet, boutons List / Status / Enqueue deploy
- Bouton « Try deploy » (bloqué en Trust=0)

**Parcours utilisateur :**
1. Vérifier le statut Openship
2. **Enqueue deploy** → objectif dans la file Autopilot
3. Activer **Autopilot ON**
4. La boucle exécute le déploiement réel

```mermaid
flowchart LR
    A[UI Deploy] -->|Enqueue| B[File Autopilot]
    B -->|Trust=1 ON| C[openship_deploy]
    A -.->|Try deploy| X[Bloqué Trust=0]
```

**Trust=0 :** L'UI ne déploie jamais directement — enqueue uniquement.

---

### 🐙 GitHub — Recherche et métadonnées

**À quoi ça sert :** Explorer des dépôts GitHub sans quitter Gaia.

**Ce que vous voyez :**
- Champs Recherche, Owner, Repo
- Boutons search_repos / repo_info
- Résultats JSON

**Parcours utilisateur :**
1. Saisir une requête → search
2. Ou owner/repo → repo_info
3. Consulter les métadonnées

**Trust=0 :** Lecture API publique uniquement.

---

## Groupe 3 — Intégrations

### 📡 Sense — Présence RuView (CSI)

**À quoi ça sert :** Détecter la présence dans une pièce via Wi-Fi CSI (ESP32).

**Ce que vous voyez :**
- Champ pièce (`salon`)
- Boutons : Onboard / Présence / Claim check / Monitor
- Sortie JSON

**Parcours utilisateur :**
1. Onboard (premier usage)
2. **Présence** pour une pièce
3. Claim-check optionnel
4. Monitor pour l'état global

**Backends réels :** Capteur ESP32 si présent ; message honnête sinon.

---

### 🌍 World — Briefs WorldMonitor

**À quoi ça sert :** Recevoir des briefs géopolitiques, tech ou énergie.

**Ce que vous voyez :**
- Combo catégorie (world / tech / energy)
- Champ pays optionnel
- Boutons Brief / Cache

**Parcours utilisateur :**
1. Choisir catégorie (+ pays)
2. **Brief** → flux RSS réels
3. Si hors-ligne → cache local
4. **Cache** → état du cache offline

**Trust=0 :** Lecture de flux — pas d'action mutante.

---

### 🐋 Fleet — Orca multi-goals

**À quoi ça sert :** Lancer plusieurs agents en parallèle sur des objectifs distincts.

**Ce que vous voyez :**
- Bannière « spawn Autopilot-only »
- Zone multi-lignes (un objectif par ligne)
- Enqueue fleet / Try spawn (bloqué) / Status

**Parcours utilisateur :**
1. Saisir un objectif par ligne
2. **Enqueue fleet** → file Autopilot
3. Autopilot ON → exécution parallèle réelle
4. Status pour suivi

**Trust=0 :** `orca_spawn` direct bloqué — enqueue uniquement.

---

## Groupe 4 — Quotidien

### 📋 Agenda — Planification quotidienne

**À quoi ça sert :** Gérer vos tâches et rappels du jour.

**Ce que vous voyez :**
- Formulaire : texte, heure HH:MM, catégorie, rappel
- Liste des tâches avec état fait/à faire
- Boutons : Lister / Basculer fait / Supprimer / Overview

**Parcours utilisateur :**
1. Ajouter une entrée
2. Lister et sélectionner
3. Basculer fait ou supprimer
4. **Overview** → synthèse intelligente

**Trust=0 :** Modifications locales agenda — pas de confirmation réseau.

---

### ✉ Courriel — Brouillons et envoi confirmé

**À quoi ça sert :** Rédiger, consulter et envoyer des emails en toute sécurité.

**Ce que vous voyez :**
- **Onglet Brouillon** : À / Sujet / Corps, Créer / Confirmer l'envoi
- **Onglet Boîte** : dossiers Graph/IMAP, Lu/Non lu, Répondre/Transférer/Supprimer
- **Onglet Config SMTP**
- **Onglet Microsoft OAuth** (QR, device code)

```mermaid
flowchart TD
    A[Rédiger email] --> B[Créer brouillon]
    B --> C[Confirmer l'envoi]
    C --> D{Dialogue Trust=0}
    D -->|Annuler| E[Brouillon conservé]
    D -->|Confirmer + jeton| F[Envoi réel]
    F --> G[Brouillon retiré]
```

**Trust=0 :** Envoi, réponse, transfert, suppression → dialogue + `confirm_token`.

---

### 📁 Fichiers — RAG documents et snapshots

**À quoi ça sert :** Interroger vos documents locaux et gérer les archives.

**Ce que vous voyez :**
- Champ question RAG
- Boutons : Query / Indexer docs / Snapshots / OCR HF

**Parcours utilisateur :**
1. Poser une question
2. **Query** → recherche locale
3. **Indexer** si corpus à jour
4. **Snapshots** pour les archives

**Trust=0 :** Indexation locale ; HuggingFace = opt-in explicite.

---

### 💭 Rêves — Rêves de Gaia

**À quoi ça sert :** Explorer les cycles oniriques de Ga-ia et les illustrer.

**Ce que vous voyez :**
- Boutons : Rêver / Dernier / Historique / Illustrer / Image HF / Édit HF
- Zone texte JSON

**Parcours utilisateur :**
1. **Rêver** → nouveau cycle
2. **Dernier** ou **Historique**
3. **Illustrer** localement
4. Optionnel : Image/Édit HF (cloud opt-in)

**Trust=0 :** Local par défaut.

---

## Groupe 5 — Système

### 🌐 Réseau — Wi-Fi et Bluetooth

**À quoi ça sert :** Gérer vos connexions réseau et appareils Bluetooth.

**Ce que vous voyez :**
- Label backend réel (Windows/netsh, etc.)
- Bouton **Trust 0/1** + voyant
- Onglets Wi-Fi et Bluetooth (listes, statuts, case « Forcer »)

**Parcours utilisateur :**
1. Scanner réseaux / appareils
2. Sélectionner une entrée
3. Connecter (dialogue SSID/mot de passe si besoin)
4. Confirmation si `needs_confirm` ou case « Forcer »

```mermaid
flowchart TD
    A[Scanner] --> B[Sélectionner]
    B --> C[Connecter]
    C --> D{Confirmation ?}
    D -->|Oui| E[Jeton confirm_token]
    D -->|Non| F[Connexion directe]
    E --> G[Action réseau]
```

**Trust=0 :** Mutations avec dialogue ; toggle Trust=1 active Autopilot.

---

### 💚 Santé — Diagnostic système

**À quoi ça sert :** Surveiller l'état de votre cluster et de Gaia-OS.

**Ce que vous voyez :**
- Résumé cluster, liste nœuds RJ45
- Boutons : Diagnose / Presence / Telemetry / Snapshot santé / Stack OS

**Parcours utilisateur :**
1. Chargement des nœuds cluster
2. Sélectionner un nœud
3. Diagnose ou Telemetry
4. **Stack OS** → vue globale backends

**Trust=0 :** Lecture et diagnostic uniquement.

---

### 👁 Vision — Caméras et seuil facial

**À quoi ça sert :** Utiliser vos caméras locales pour la détection de présence.

**Ce que vous voyez :**
- Liste des caméras détectées
- Boutons : Caméras / Statut / Seuil recommandé / Scène HF

**Parcours utilisateur :**
1. Rafraîchir la liste caméras
2. Consulter le statut présence
3. Seuil recommandé
4. Optionnel : Scène HF (cloud opt-in)

**Trust=0 :** Lecture capteurs local.

---

### 🔊 Voix — Audio local et synthèse

**À quoi ça sert :** Faire parler Ga-ia et utiliser vos périphériques audio.

**Ce que vous voyez :**
- Champ texte à prononcer
- Liste micros / enceintes
- Boutons : Audio devices / Speak / STT HF

**Parcours utilisateur :**
1. Lister les périphériques
2. Saisir texte → **Speak**
3. Optionnel : STT HF (cloud opt-in)

**Trust=0 :** TTS local ; HF opt-in.

---

### 🏠 Maison — Domotique locale

**À quoi ça sert :** Contrôler vos appareils domotiques connectés.

**Ce que vous voyez :**
- Liste `entity_id` + état
- Boutons : Lister appareils / Toggle

**Parcours utilisateur :**
1. Lister les appareils
2. Sélectionner un entity
3. **Toggle** explicite
4. Rafraîchir l'état

**Trust=0 :** Chaque action est explicite — pas d'automatisation silencieuse.

---

## Groupe 6 — Création

### 🧊 Studio 3D — Génération STL

**À quoi ça sert :** Créer des pièces 3D à partir d'une description textuelle.

**Ce que vous voyez :**
- Champ prompt (description de la pièce)
- Nom optionnel
- Boutons : Générer STL / Mesh HF

**Parcours utilisateur :**
1. Décrire la pièce en langage naturel
2. **Générer STL** → fichier local
3. Consulter le chemin/résultat JSON
4. Optionnel : Mesh HF (cloud opt-in)

**Trust=0 :** Génération locale ; HF opt-in.

---

## Modèle Trust — Résumé visuel

```mermaid
flowchart TB
    subgraph T0["Trust=0 — Mode interactif (défaut)"]
        CH[Chat] -->|bloqué| M1[Mail send]
        CH -->|bloqué| M2[Wi-Fi/BT mutatif]
        CH -->|bloqué| M3[Deploy direct]
        UI[UI dédiée] -->|dialogue + jeton| OK[Action confirmée]
    end
    subgraph T1["Trust=1 — Autopilot ON"]
        AP[Agent loop] --> D[Deploy réel]
        AP --> F[Fleet spawn]
        AP --> O[Autres mutations]
    end
    T0 -.->|Activer ON| T1
    T1 -.->|Kill / OFF| T0
```

| Action | Trust=0 | Trust=1 (Autopilot) |
|--------|---------|---------------------|
| Envoyer un email | Dialogue + jeton (UI Mail) | — |
| Connecter Wi-Fi/BT | Dialogue + jeton (UI Réseau) | — |
| Déployer un projet | Enqueue seulement | Exécution réelle |
| Spawner agents fleet | Enqueue seulement | Exécution réelle |
| Chat / Terminal | Lecture, outils sûrs | — |

### Langage courant (intentions NL)

Depuis le **Chat** ou via `goal …` (Autopilot), tu peux demander en français :

| Exemple | Action |
|---------|--------|
| `génère une image d'un chat sur la lune` | Illustration SD locale (module Rêves) |
| `scan wifi` / `statut bluetooth` | Réseau |
| `montre mon agenda` / `ajoute à l'agenda rappel 8h café` | Agenda |
| `brief monde` / `présence salon` | World / Sense |
| `diagnostic système` / `cluster` | Santé |
| `génère un stl d'une vis M6` | Studio 3D |
| `déploie le projet` | Enqueue Autopilot (Trust=1) |

Commande aide : `intentions` dans le chat. Routeur : `core/nl_intents.py`.

---

## Lancement

```bat
Lancer-GaiaOpal.bat
Lancer-GaiaOpal-Avec-Ollama.bat   REM + warmup modèle local
```

**Présentation interactive :** [`index.html`](index.html)
