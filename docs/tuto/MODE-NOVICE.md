# Tutoriel Gaia-Opal — Mode simple & Mode expert

*Guide pas à pas · v1.2 · Août 2026*

> **📘 Tutoriel principal :** [**GUIDE-NOVICE-MINIMAL.md**](GUIDE-NOVICE-MINIMAL.md)  
> **Interface actuelle :** Gaia Minimal · GaiaMinimalShell · 7 agents · savoir 🧠 · 24 modules expert.

> **Interface (historique) :** thème Orange Rouille — galerie [`wasteland-premium.html`](wasteland-premium.html)

Ce tutoriel vous accompagne **de l’installation à l’utilisation quotidienne** de Gaia-Opal avec l’interface **mode simple** (chat type ChatGPT) et le **mode expert** (21 modules organisés).

> **Qui est ce guide pour ?** Toute personne qui veut utiliser Ga-ia **sans connaître le code**, en parlant naturellement en français.

---

## Avant de commencer

| Élément | Détail |
|---------|--------|
| **Système** | Windows 10 ou 11 (recommandé) |
| **Lancement** | Double-clic sur `Lancer-GaiaOpal.bat` |
| **Connexion** | Fonctionne **hors ligne** ; Ollama améliore les réponses (optionnel) |
| **Sécurité** | Trust=0 : les actions sensibles demandent **votre confirmation** |

---

## Partie 1 — Premier lancement (étapes 1 à 4)

### Étape 1 — Ouvrir Gaia-Opal

1. Allez dans le dossier **Gaia-Supervisor** (ou le raccourci Bureau).
2. Double-cliquez sur **`Lancer-GaiaOpal.bat`**.
3. Attendez quelques secondes : la fenêtre Gaia-Opal s’ouvre.

**Résultat attendu :** une grande fenêtre sombre avec **Ga-ia** au centre — c’est le **mode simple**.

![Écran d'accueil — mode simple](screenshots/01-fenetre-mode-simple.png)

---

### Étape 2 — Repérer l’écran d’accueil

En mode simple, vous voyez **deux zones** :

| Zone | Emplacement | Rôle |
|------|-------------|------|
| **Chat** | Gauche (large) | Parler à Ga-ia, lire les réponses |
| **Caméra & Micro** | Droite (étroit) | Aperçu caméra, niveau du micro |

En haut du chat :

- **🧊 Ga-ia** — nom de l’assistant
- **☐ Mode autonome** — Autopilot (voir partie 4)
- **⚙ Mode expert** — bascule vers les 21 modules

> **Note :** la barre latérale gauche et la colonne d’état à droite sont **masquées** en mode simple — c’est normal.

![Vue annotée — chat à gauche, média à droite](screenshots/01-fenetre-mode-simple.png)

---

### Étape 3 — Lire le message de bienvenue

Ga-ia affiche un premier message qui explique ce qu’elle peut faire :

- créer une image ou un objet 3D ;
- consulter l’agenda ;
- activer caméra ou micro ;
- lancer le mode autonome.

**Action :** lisez ce message — aucun clic requis.

---

### Étape 4 — Tester une suggestion rapide

Sous le chat, quatre **boutons suggérés** apparaissent, par exemple :

- *« Que peux-tu faire pour moi ? »*
- *« Crée une image… »*
- *« Montre ma caméra »*

1. Cliquez sur **« Que peux-tu faire pour moi ? »**.
2. Observez la séquence :
   - bulle bleue **Vous** (votre message) ;
   - bulle grise **Réflexion** (ce que Ga-ia comprend) ;
   - bulle verte **Ga-ia** (la réponse en français simple).

**Résultat attendu :** aucun code, aucun JSON — uniquement du texte lisible.

---

## Partie 2 — Converser avec Ga-ia (étapes 5 à 9)

### Étape 5 — Poser une question libre

1. Cliquez dans le champ en bas : *« Décrivez ce que vous voulez… »*.
2. Tapez par exemple : **« Quelle heure est-il ? »** ou **« Résume mon agenda »**.
3. Appuyez sur **Entrée** ou cliquez **Envoyer**.

**Astuce :** parlez comme à un collègue — pas besoin de commandes techniques.

---

### Étape 6 — Comprendre les bulles

| Bulle | Couleur | Signification |
|-------|---------|---------------|
| **Vous** | Bleue | Ce que vous avez écrit |
| **Réflexion** | Grise | Analyse interne de Ga-ia (avant l’action) |
| **Ga-ia** | Verte | Réponse finale, en langage courant |
| **Action** | Orange | Confirmation d’une action (caméra, Autopilot…) |
| **Oups** | Rouge | Erreur expliquée simplement |

![Exemple de conversation — Vous, Réflexion, Ga-ia](screenshots/02-mode-simple-conversation.png)

---

### Étape 7 — Créer une image

1. Tapez : **« Crée une image d’un coucher de soleil sur la mer »**.
2. Lisez la **Réflexion** : Ga-ia indique qu’elle lance une génération.
3. Attendez la réponse **Ga-ia** : *« C’est fait »* ou instructions pour retrouver le fichier.

**Résultat attendu :** l’image est enregistrée dans vos dossiers Gaia (module Fichiers en mode expert).

---

### Étape 8 — Générer un objet 3D

1. Tapez : **« Génère un objet 3D : une tasse »**.
2. Ga-ia prépare un fichier STL.
3. Si une confirmation est demandée (Trust=0), **validez** dans la boîte de dialogue.

---

### Étape 9 — Consulter l’agenda

1. Tapez : **« Montre mon agenda »** ou **« Qu’ai-je prévu aujourd’hui ? »**.
2. Ga-ia résume vos entrées agenda.

> En mode simple, le module Agenda ne s’ouvre pas automatiquement — tout passe par le chat.

---

## Partie 3 — Caméra et micro (étapes 10 à 15)

### Étape 10 — Activer la caméra (bouton)

![Panneau Caméra & Micro à droite du chat](screenshots/01-fenetre-mode-simple.png)

1. Regardez le panneau **📷 Caméra & 🎤 Micro** à droite.
2. Choisissez votre caméra dans la liste déroulante (si plusieurs).
3. Cliquez **📷 Activer la caméra**.
4. L’aperçu live apparaît dans le cadre.

**Résultat attendu :** le bouton affiche *« Caméra active »* et le statut indique *« Caméra allumée »*.

---

### Étape 11 — Activer la caméra (langage naturel)

1. Dans le chat, tapez : **« Montre ma caméra »** ou **« Active la webcam »**.
2. Une bulle **Action** confirme : *« Caméra activée — regardez le panneau à droite. »*

Les deux méthodes (bouton ou phrase) font la même chose.

---

### Étape 12 — Activer le micro

1. Cliquez **🎤 Activer le micro** dans le panneau média.
2. Des **barres vertes** bougent quand vous parlez.
3. Ou tapez dans le chat : **« Active le micro »**.

**Couper le son :** bouton **🔇 Couper le son** — le micro reste actif mais muet.

---

### Étape 13 — Basculer caméra ↔ micro

1. Cliquez **↔ Caméra / Micro** pour afficher l’autre vue sans éteindre les périphériques.
2. Le statut en bas indique *« Affichage : caméra »* ou *« micro »*.

---

### Étape 14 — Masquer le panneau média

1. Cliquez **Masquer** en haut à droite du panneau média.
2. Le chat prend plus de place.
3. Cliquez **Afficher** pour le rouvrir.

**Par le chat :** *« Cache la caméra »* ou *« Masque la caméra »* éteint la caméra.

---

### Étape 15 — Changer de périphérique

Si vous avez plusieurs caméras ou micros :

1. Ouvrez la liste déroulante sous l’aperçu.
2. Sélectionnez l’appareil souhaité.
3. Réactivez caméra ou micro si nécessaire.

---

## Partie 4 — Mode autonome / Autopilot (étapes 16 à 19)

Le **mode autonome** permet à Ga-ia d’exécuter une file d’objectifs sans que vous cliquiez à chaque étape.

### Étape 16 — Activer avec la case à cocher

![Mode autonome coché en haut du chat](screenshots/03-mode-simple-autopilot.png)

1. En haut du chat, cochez **☑ Mode autonome**.
2. Une bulle **Action** confirme l’activation.
3. Décochez pour arrêter.

---

### Étape 17 — Activer par le chat

Tapez l’une de ces phrases :

- *« Active le mode autonome »*
- *« Autopilot on »*
- *« Mode autonome »*

Pour arrêter :

- *« Arrête l’autopilot »*
- *« Autopilot off »*

---

### Étape 18 — Donner un objectif

1. Avec le mode autonome **activé**, décrivez un objectif :
   - *« Génère une image d’un dragon puis enregistre-la »*
   - *« Scanne le Wi-Fi et résume les réseaux »*
2. Ga-ia traite la file d’objectifs.

> Certaines actions (réseau, mail, déploiement) demandent encore **votre accord** (Trust=0).

---

### Étape 19 — Arrêt d’urgence

Si quelque chose ne va pas :

1. **Décochez** « Mode autonome » immédiatement.
2. Ou tapez **« Arrête l’autopilot »**.
3. En mode expert : module **🚀 Autopilot** → bouton **Kill**.

---

## Partie 5 — Passer en mode expert (étapes 20 à 22)

### Étape 20 — Ouvrir le mode expert

1. Cliquez **⚙ Mode expert** en haut à droite du chat.
2. La **barre latérale gauche** apparaît (284 px) avec **accès rapide**, **filtre** et **5 groupes**.
3. La colonne **état système** (CPU, réseau…) réapparaît à droite.
4. Au centre : fil d'Ariane **Gaia · Groupe** et le titre du module actif.

**Résultat attendu :** vous quittez le chat plein écran pour l'interface complète à 3 colonnes.

![Mode expert — accès rapide, filtre, fil d'Ariane](screenshots/04-fenetre-mode-expert.png)

---

### Étape 21 — Les 5 groupes de modules

| Groupe | Modules |
|--------|---------|
| **💬 Parler & Créer** | Chat, Rêves, 3D, Voix |
| **📅 Quotidien** | Agenda, Courriel, Fichiers, Réseau |
| **🏠 Environnement** | Maison, Sense, World, Vision |
| **🚀 Agent & Ops** | Autopilot, Skills, Fleet, Deploy |
| **🔧 Technique** | Terminal, Code Graph, Santé, GitHub |

Le **Cube** (accueil mode simple) n'apparaît **pas** en mode expert — utilisez **Chat** (accès rapide ou groupe Parler & Créer) pour converser.

**Astuce :** tapez dans le champ **Filtrer…** pour retrouver un module rapidement parmi les 21 apps.

---

### Étape 22 — Ouvrir un module

1. Utilisez l'**accès rapide** (Chat, Agenda, Fichiers, Réseau) ou cliquez un module dans un groupe — par ex. **📋 Agenda**.
2. Le panneau s'affiche au centre ; le fil d'Ariane indique **Gaia · Quotidien** (ou le groupe correspondant).
3. Utilisez les boutons du module (Lister, Ajouter, etc.).

**Exemple — Réseau Wi-Fi :**

![Module Réseau en mode expert](screenshots/05-mode-expert-reseau.png)

1. Cliquez **🌐 Réseau**.
2. Cliquez **Scanner**.
3. Sélectionnez un réseau → **Connecter**.
4. Entrez le mot de passe si demandé.

---

## Partie 6 — Revenir au mode simple (étape 23)

### Étape 23 — Interface simple

1. En bas de la sidebar, cliquez **🧊 Interface simple**.
2. La sidebar et la colonne d’état disparaissent.
3. Le chat Ga-ia réapparaît en plein écran.

Votre choix de mode est **mémorisé** : au prochain lancement, Gaia-Opal rouvre dans le dernier mode utilisé.

---

## Partie 7 — Scénarios du quotidien

### Scénario A — Matinée type

| # | Action | Phrase ou clic |
|---|--------|----------------|
| 1 | Lancer l’app | `Lancer-GaiaOpal.bat` |
| 2 | Voir l’agenda | *« Qu’ai-je prévu aujourd’hui ? »* |
| 3 | Créer un rappel | *« Ajoute un rappel à 15h : appeler le médecin »* |
| 4 | Vérifier le Wi-Fi | *« Scanne le Wi-Fi »* |

---

### Scénario B — Création multimédia

| # | Action | Phrase ou clic |
|---|--------|----------------|
| 1 | Image | *« Crée une illustration d’un chat astronaute »* |
| 2 | Objet 3D | *« Modèle 3D : une lampe de bureau »* |
| 3 | Caméra | *« Montre ma caméra »* |
| 4 | Retrouver les fichiers | Mode expert → **📁 Fichiers** |

---

### Scénario C — Utilisateur avancé

| # | Action | Où |
|---|--------|-----|
| 1 | Voir le code exécuté | Mode expert → **⚙ Terminal** |
| 2 | Déployer un projet | **🚀 Deploy** + Autopilot ON |
| 3 | Diagnostic machine | **💚 Santé** |
| 4 | Retour débutant | **🧊 Interface simple** |

---

## Phrases utiles (langage courant)

| Vous dites… | Ga-ia fait… |
|-------------|-------------|
| *« Que peux-tu faire ? »* | Liste ses capacités |
| *« Crée une image de… »* | Génération d’image |
| *« Objet 3D : … »* | Export STL |
| *« Montre ma caméra »* | Active la webcam |
| *« Active le micro »* | Active le micro |
| *« Scanne le Wi-Fi »* | Liste les réseaux |
| *« Mon agenda »* | Synthèse agenda |
| *« Rédige un mail à… »* | Brouillon courriel |
| *« Mode autonome »* | Active Autopilot |
| *« Arrête l’autopilot »* | Désactive Autopilot |

---

## Dépannage

| Problème | Solution |
|----------|----------|
| **Fenêtre ne s’ouvre pas** | Vérifiez Python 3.11 + PyQt6 ; relancez `Lancer-GaiaOpal.bat` |
| **Réponses courtes / peu intelligentes** | Installez [Ollama](https://ollama.com) et lancez `Lancer-GaiaOpal-Avec-Ollama.bat` |
| **Caméra introuvable** | Vérifiez qu’aucune autre app ne l’utilise ; changez de caméra dans la liste |
| **Micro sans barres** | Autorisez le micro Windows ; testez un autre micro dans la liste |
| **Action bloquée** | Normal (Trust=0) — lisez la boîte de dialogue et confirmez |
| **Je veux tous les modules** | Cliquez **⚙ Mode expert** |
| **Trop compliqué** | Cliquez **🧊 Interface simple** ou `Reset-UI-Mode-Simple.bat` |

### L'app ne ressemble pas au PDF ?

Si vous voyez l'**ancien Cube** (schéma « Quelle sera votre création », sidebar avec les 21 apps listées une par une) au lieu du **chat Ga-ia** :

1. **Mettez à jour le code** : `git pull` dans `Gaia-Supervisor`
2. **Réinitialisez le mode** : double-clic `Reset-UI-Mode-Simple.bat`
3. **Relancez** : `Lancer-GaiaOpal-Mode-Simple.bat`

| Écran attendu (PDF) | Ancien écran (à remplacer) |
|---------------------|----------------------------|
| Chat plein écran, bulles Vous / Ga-ia | Cube 2.5D avec 6 nœuds |
| Pas de sidebar à gauche | Sidebar avec 21 apps |
| Panneau Caméra & Micro à droite | Colonne « État système » |

> Si vous lancez `Gaia-Opal-<version>.exe` (MSI), recompilez avec `BUILD-AND-INSTALL.md` — l'exe peut être une version antérieure à v1.2.

---

## Documents complémentaires

| Document | Contenu |
|----------|---------|
| [GETTING-STARTED.md](../GETTING-STARTED.md) | Installation détaillée |
| [TUTO-FONCTIONNEMENT.md](TUTO-FONCTIONNEMENT.md) | Tutoriel illustré complet v1.2 |
| [COMPAGNON-VIVANT.md](../COMPAGNON-VIVANT.md) | Ambiances compagnon vivant |
| [ROADMAP-UI-NOVICE-EXPERT.md](../ROADMAP-UI-NOVICE-EXPERT.md) | Feuille de route UI v1.2 (livré) |
| [exports/Gaia-Opal-Presentation-Ergonomie.pdf](../presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) | **Comparaison 21 modules** (recommandé) |
| [exports/Gaia-Opal-Tuto-Fonctionnement.pdf](../presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) | Tutoriel illustré PDF |
| [exports/Gaia-Opal-Tuto-Modes.pdf](../presentation/exports/Gaia-Opal-Tuto-Modes.pdf) | Cartographie modules PDF |

### Régénérer les captures et PDF

```bat
Creer-Presentation-Ergonomie.bat
Creer-Tuto-Fonctionnement.bat
scripts\Capture-Tuto-Screenshots.bat
```

---

## Récapitulatif en 10 étapes

1. **Lancer** `Lancer-GaiaOpal.bat`
2. **Lire** le message de bienvenue Ga-ia
3. **Cliquer** une suggestion ou **taper** une question
4. **Observer** Réflexion → Réponse
5. **Activer** caméra ou micro (bouton ou phrase)
6. **Cocher** Mode autonome si besoin
7. **Décrire** un objectif en français
8. **Passer** en ⚙ Mode expert pour les modules avancés
9. **Naviguer** les 5 groupes de la sidebar
10. **Revenir** via 🧊 Interface simple

---

*Gaia-Opal v1.2 · Trust=0 · Offline-first · Document mis à jour août 2026*
