# Tutoriel de fonctionnement — Gaia-Opal v1.2

*Guide illustré · interface minimaliste · mode expert · 24 modules*

> **📘 Tutoriel principal :** [**GUIDE-NOVICE-MINIMAL.md**](GUIDE-NOVICE-MINIMAL.md) — chat, 7 agents, centre d'intelligence, exemples quotidiens.  
> **Pour qui ?** Famille, télétravail, curieux — sans connaître le code.

> **Note :** ce document contient des sections historiques (ambiances `NoviceHome`, 21 modules, Orange Rouille). L'interface **actuelle** utilise `GaiaMinimalShell` et **24 apps**. Voir aussi [AGENTS-SPECIALISES.md](../AGENTS-SPECIALISES.md) et [KNOWLEDGE.md](../KNOWLEDGE.md).

---

## Sommaire

1. [Démarrage rapide](#1-démarrage-rapide)
2. [Mode simple — interface minimaliste](#2-mode-simple--interface-minimaliste)
3. [Les 7 agents spécialisés](#3-les-7-agents-spécialisés)
4. [Centre d'intelligence](#4-centre-dintelligence)
5. [Caméra et micro](#5-caméra-et-micro)
6. [Mode expert — 5 groupes](#6-mode-expert--5-groupes)
7. [Les 24 modules en détail](#7-les-24-modules-en-détail)
8. [Trust et sécurité](#8-trust-et-sécurité)
9. [Commandes utiles](#9-commandes-utiles)

---

## 1. Démarrage rapide

| Élément | Détail |
|---------|--------|
| **Lancement** | `Lancer-GaiaOpal-Mode-Simple.bat` |
| **Système** | Windows 10/11 · Python 3.11 + PyQt6 |
| **Hors ligne** | Agenda, fichiers, 3D, voix — sans Internet |
| **Ollama** | Optionnel — améliore le chat (`Lancer-GaiaOpal-Avec-Ollama.bat`) |

**Résultat attendu :** fenêtre sombre **Gaia Minimal**, chat central, agents en haut, média en bas.

![Mode simple — fenêtre principale](screenshots/01-fenetre-mode-simple.png)

> Captures à jour : `docs/validation/screenshots/minimal-ui/` · générer avec `python scripts/capture_minimal_ui.py`

---

## 2. Mode simple — interface minimaliste

L'écran d'accueil actuel (`GaiaMinimalShell`) est un **chat unique** enrichi de :

| Élément | Rôle |
|---------|------|
| **Chips agents** (✨🧠🎨⚙👁📅🚀) | Forcer ou laisser router un domaine (Savoir, Création, Système…) |
| **🧠** | Ouvre le **centre d'intelligence** (ajout, index, recherche) |
| **Auto** | Toggle Autopilot (mode autonome — désactivé par défaut) |
| **Expert** | Bascule vers les 24 modules |
| **Suggestions** | Wifi, agenda, savoir, diagnostic… |
| **Bulles** | Vous · Ga-ia · Action · Savoir · Erreur |

### Exemples à essayer

```
Scanne le wifi
Mon agenda
Ajoute au savoir que le code invité est sur le frigo
Génère une image d'une forêt au crépuscule
Diagnostic système
help
```

Guide complet : [**GUIDE-NOVICE-MINIMAL.md**](GUIDE-NOVICE-MINIMAL.md)

---

## 3. Les 7 agents spécialisés

| Icône | Agent | Exemples |
|-------|-------|----------|
| ✨ | Ga-ia (auto) | Tout — routage automatique |
| 🧠 | Savoir | « Retiens que… », « Cherche dans le savoir » |
| 🎨 | Création | Images, rêves, STL |
| ⚙ | Système | Wifi, diagnostic, cluster |
| 👁 | Vision | Caméras, visages |
| 📅 | Quotidien | Agenda, mail, domotique |
| 🚀 | Ops | Autopilot, GitHub, deploy |

Détail : [AGENTS-SPECIALISES.md](../AGENTS-SPECIALISES.md)

---

## 4. Centre d'intelligence

Le savoir Gaia regroupe faits, documents indexés et notes — **100 % local**.

| Action | Chat | Panneau 🧠 |
|--------|------|------------|
| Ajouter | « Ajoute au savoir que… » | Zone texte + Ajouter |
| Indexer | « Indexe le savoir » | Indexer tout |
| Chercher | « Cherche dans le savoir : … » | Champ recherche |
| Stats | « État du savoir » | Bandeau stats |

Détail : [KNOWLEDGE.md](../KNOWLEDGE.md)

---

## 5. Caméra et micro

La **barre média** est en **bas** de la fenêtre mode simple (caméra + micro). Pour la reconnaissance faciale avancée : mode expert → **Vision**.

---

## 6. Mode expert — 5 groupes

| Groupe | Modules |
|--------|---------|
| 💬 Parler & Créer | Chat, Rêves, 3D, Voix, **Images** |
| 📅 Quotidien | Agenda, Courriel, Fichiers, **Savoir**, Réseau |
| 🏠 Environnement | Maison, Sense, World, Vision |
| 🚀 Agent & Ops | Autopilot, Skills, Fleet, Deploy |
| 🔧 Technique | Terminal, Code Graph, Santé, GitHub, **Unreal** |

Liste complète : [APPS.md](../APPS.md)

---

## 7. Les 24 modules en détail

Voir le tableau complet dans [APPS.md](../APPS.md) et le [GUIDE-NOVICE-MINIMAL.md](GUIDE-NOVICE-MINIMAL.md#9--les-24-modules--que-fait-chacun-).

---

## 8. Trust et sécurité

Trust=0 : mail, wifi, deploy et écritures Unreal demandent **votre confirmation**. Détail : [TRUST-AND-SECURITY.md](../TRUST-AND-SECURITY.md)

---

## 9. Commandes utiles

| Commande | Effet |
|----------|-------|
| `help` | Aide |
| `intentions` | Phrases NL reconnues |
| `tools` / `skills` | Catalogues |
| `autopilot on/off/kill` | Autopilot |
| `goal <texte>` | Objectif Autopilot |
| `status` / `cluster` | État système |

---

## Annexe — Interface historique (NoviceHome)

*Les sections ci-dessous décrivent l'ancienne interface « ambiances + accès rapide ». Elle reste dans le code (`ui/novice_home.py`) mais n'est plus l'écran par défaut.*

## 2 bis. Mode simple — le chat (historique)

Ga-ia est votre assistant dans **une seule fenêtre** — pas besoin de choisir parmi 21 apps.

### Anatomie de l'écran

| Zone | Rôle |
|------|------|
| **En-tête** | Ga-ia · Mode autonome · Mode expert |
| **Ambiances** | Barre scrollable — change les suggestions |
| **Chat** | Bulles Vous / Réflexion / Ga-ia |
| **Suggestions** | 4 boutons cliquables sous le chat |
| **Média** | Caméra + micro à droite |

![Conversation exemple](screenshots/02-mode-simple-conversation.png)

### Les bulles

| Bulle | Couleur | Signification |
|-------|---------|---------------|
| **Vous** | Bleue | Votre message |
| **Réflexion** | Grise | Ce que Ga-ia comprend |
| **Ga-ia** | Verte | Réponse finale |
| **Action** | Orange | Confirmation (caméra, ambiance…) |

### Exemple pas à pas

1. Cliquez **« Que peux-tu faire pour moi ? »**
2. Lisez la réponse en français simple
3. Essayez **« Crée une image d'un coucher de soleil »**
4. La génération se lance (GPU recommandé)

---

## 3. Ambiances compagnon vivant

Sous l'en-tête, une rangée d'**ambiances** adapte les suggestions au style d'usage souhaité.

![Ambiance Voix & images](../validation/screenshots/cube-voice-image.png)

| Ambiance | Usage | Modules |
|----------|-------|---------|
| ✨ Découverte | Tout ce que Ga-ia sait faire | cube, chat |
| 🎙️ Voix & images | Parler et créer des visuels | chat, voice, dreams |
| 🖼️ Photos & style | Illustrations soignées | dreams, studio3d, vision |
| 📷 Images HD | Qualité visuelle | dreams, vision, chat |
| 🎬 Vidéo & mouvement | Caméra live | vision, voice, dreams |
| 📞 Appels & mémoire | Voix + continuité | voice, chat, agenda |
| 🔒 Mémoire privée | RAG local | files, chat, agenda |
| 🎭 Scénarios & rôles | Histoires et skills | dreams, chat, skills |
| 💬 Chat libre | Modèle Ollama local | chat |
| ⚡ Session rapide | Questions express | chat, agenda |
| 👥 Personnages | Bibliothèque skills | skills, dreams, chat |

**Comment :** cliquez une ambiance → les 4 suggestions changent → essayez-en une.

Voir aussi : `docs/COMPAGNON-VIVANT.md`

---

## 4. Caméra et micro

Panneau **📷 Caméra & 🎤 Micro** à droite du chat :

1. Choisissez la caméra dans la liste
2. **Activer la caméra** → aperçu live
3. **Activer le micro** → barres de niveau
4. **Masquer** pour agrandir le chat

Par le chat : *« Montre ma caméra »* · *« Active le micro »*

![Mode simple avec média](screenshots/01-fenetre-mode-simple.png)

---

## 5. Mode expert — 5 groupes

Cliquez **⚙ Mode expert** — la sidebar gauche (accès rapide, filtre, 5 groupes) et la colonne d'état réapparaissent. Au centre : fil d'Ariane et titre du module (`CenterStage`).

![Mode expert](../validation/screenshots/00-expert-chat.png)

| Groupe | Modules |
|--------|---------|
| 💬 Parler & Créer | Chat, Rêves, 3D, Voix |
| 📅 Quotidien | Agenda, Courriel, Fichiers, Réseau |
| 🏠 Environnement | Maison, Sense, World, Vision |
| 🚀 Agent & Ops | Autopilot, Skills, Fleet, Deploy |
| 🔧 Technique | Terminal, Code Graph, Santé, GitHub |

![Sidebar — accès rapide, filtre, fil d'Ariane](screenshots/04-fenetre-mode-expert.png)

Retour mode simple : bouton **Interface simple** en bas de la sidebar.

---

## 6. Les 21 modules en détail

### 🧊 Cube (`cube`)

**Groupe :** 🧊 Accueil

Votre salon numérique — chat Ga-ia sans liste d'apps intimidante.

![Cube](screenshots/01-fenetre-mode-simple.png)

**Étapes :**
1. Lancez Lancer-GaiaOpal-Mode-Simple.bat.
2. Lisez le message de bienvenue et les suggestions cliquables.
3. Choisissez une ambiance sous l'en-tête — les idées changent.
4. Utilisez caméra/micro à droite sans passer en expert.

**Phrases à essayer :**
- *« Que peux-tu faire pour moi ? »*
- *« Crée une image d'un coucher de soleil »*
- *« Montre ma caméra »*

**Limites réelles (v1.2) :**
- ⚠ Pas de sidebar 21 modules — passez en expert si besoin.
- ⚠ Python 3.11 + PyQt6 requis.

---

### 💬 Chat (`chat`)

**Groupe :** 💬 Parler & Créer

Parlez à Ga-ia en français — elle route vers le bon module.

![Chat](../validation/screenshots/chat.png)

**Étapes :**
1. Tapez dans le champ en bas ou cliquez une suggestion.
2. Lisez Réflexion (gris) puis Ga-ia (vert).
3. Mode expert : module Chat avec sélecteur de modèle Ollama.

**Phrases à essayer :**
- *« Résume mon agenda »*
- *« Scanne le Wi-Fi »*
- *« Génère une image d'un dragon »*

**Limites réelles (v1.2) :**
- ⚠ Pas d'envoi mail/Wi-Fi direct depuis le chat (Trust=0).
- ⚠ Qualité = modèle Ollama installé.

---

### 📋 Agenda (`agenda`)

**Groupe :** 📅 Quotidien

Agenda familial — tâches, rappels, overview du jour.

![Agenda](screenshots/06-mode-expert-agenda.png)

**Étapes :**
1. Mode expert → 📅 Quotidien → Agenda.
2. Saisissez texte + heure → Ajouter.
3. Overview pour un résumé IA de la journée.
4. Vue Brut pour export JSON.

**Phrases à essayer :**
- *« Montre mon agenda »*
- *« Qu'ai-je prévu aujourd'hui ? »*
- *« Ajoute rendez-vous dentiste 14h »*

**Limites réelles (v1.2) :**
- ⚠ Pas de sync Google/Outlook en v1.2.
- ⚠ Suppression sans undo.

---

### ✉ Courriel (`mail`)

**Groupe :** 📅 Quotidien

Courriel sécurisé — brouillon puis validation parentale.

![Courriel](../validation/screenshots/mail.png)

**Étapes :**
1. Onglet Brouillon : destinataire, objet, corps.
2. Créer brouillon → Confirmer l'envoi (dialogue obligatoire).
3. OAuth Microsoft (QR) dans l'onglet Configuration si M365.

**Phrases à essayer :**
- *« Rédige un mail à maman pour les vacances »*
- *« Liste mes messages »*

**Limites réelles (v1.2) :**
- ⚠ Envoi impossible sans confirmation.
- ⚠ SMTP/Graph à configurer.

---

### 🌐 Réseau (`network`)

**Groupe :** 📅 Quotidien

Wi-Fi et Bluetooth — scanner, connecter, statut.

![Réseau](screenshots/05-mode-expert-reseau.png)

**Étapes :**
1. Onglet Wi-Fi : Scanner → sélectionner SSID → Connecter.
2. Mot de passe + confirmation si demandé.
3. Onglet Bluetooth : scan, appairage, sync.

**Phrases à essayer :**
- *« Scanne le Wi-Fi »*
- *« Connecte-moi au réseau Maison »*

**Limites réelles (v1.2) :**
- ⚠ Chaque connexion = confirmation.
- ⚠ Forcer = dialogue supplémentaire.

---

### 📁 Fichiers (`files`)

**Groupe :** 📅 Quotidien

Vos documents — recherche RAG intelligente en français.

![Fichiers](../validation/screenshots/files.png)

**Étapes :**
1. Indexer docs une première fois.
2. Query : posez une question (« budget vacances »).
3. OCR HF optionnel si hf_spaces_enabled.

**Phrases à essayer :**
- *« Cherche dans mes documents budget »*
- *« Indexe mes fichiers »*

**Limites réelles (v1.2) :**
- ⚠ OCR cloud = opt-in.
- ⚠ Re-indexer si dossiers déplacés.

---

### 💭 Rêves (`dreams`)

**Groupe :** 💬 Parler & Créer

Rêves et illustrations — créativité familiale.

![Rêves](../validation/screenshots/dreams.png)

**Étapes :**
1. Rêver → cycle onirique texte.
2. Illustrer → PNG local (SD-Turbo si GPU).
3. Image HF = opt-in cloud.

**Phrases à essayer :**
- *« Génère un rêve sur la mer »*
- *« Illustre le dernier rêve »*

**Limites réelles (v1.2) :**
- ⚠ GPU recommandé.
- ⚠ Image HF = opt-in.

---

### 🧊 3D (`studio3d`)

**Groupe :** 💬 Parler & Créer

Impression 3D — prompt → fichier STL local.

![3D](../validation/screenshots/studio3d.png)

**Étapes :**
1. Décrivez l'objet dans Prompt.
2. Générer STL → fichier dans models/.
3. Mesh HF pour meshes complexes (opt-in).

**Phrases à essayer :**
- *« Objet 3D : une étagère »*
- *« Génère un STL d'une tasse »*

**Limites réelles (v1.2) :**
- ⚠ Qualité = prompt + CadQuery.
- ⚠ Pas de CAO assemblages avancée.

---

### 🔊 Voix (`voice`)

**Groupe :** 💬 Parler & Créer

Ga-ia vous parle — TTS local et liste micros.

![Voix](../validation/screenshots/voice.png)

**Étapes :**
1. Saisissez un texte → Speak.
2. Lister périphériques audio.
3. STT HF = opt-in cloud.

**Phrases à essayer :**
- *« Dis bonjour Gaia »*
- *« Parle-moi avec la synthèse vocale »*

**Limites réelles (v1.2) :**
- ⚠ STT cloud = opt-in.
- ⚠ Pas de téléphonie.

---

### 👁 Vision (`vision`)

**Groupe :** 🏠 Environnement

Caméras USB — aperçu live et présence.

![Vision](../validation/screenshots/vision.png)

**Étapes :**
1. Rafraîchir liste caméras.
2. Aperçu live (mode simple : panneau média).
3. Scène HF = description cloud opt-in.

**Phrases à essayer :**
- *« Active la caméra »*
- *« Liste les caméras USB »*

**Limites réelles (v1.2) :**
- ⚠ Pas d'enregistrement cloud par défaut.
- ⚠ Scène HF = opt-in.

---

### 🏠 Maison (`home`)

**Groupe :** 🏠 Environnement

Domotique — lumières et prises du foyer.

![Maison](../validation/screenshots/home.png)

**Étapes :**
1. Lister appareils (Home Assistant configuré).
2. Sélectionner → Toggle on/off explicite.

**Phrases à essayer :**
- *« Liste domotique »*
- *« Allume la lumière du salon »*

**Limites réelles (v1.2) :**
- ⚠ Chaque toggle = clic.
- ⚠ domotic.py requis.

---

### 📡 Sense (`sense`)

**Groupe :** 🏠 Environnement

Présence pièce via Wi-Fi CSI (ESP32 RuView).

![Sense](../validation/screenshots/sense.png)

**Étapes :**
1. Onboard docker-demo si premier usage.
2. Présence (réel) avec nom de pièce.
3. Claim check pour lint texte.

**Phrases à essayer :**
- *« Présence salon ? »*
- *« Y a-t-il quelqu'un dans la chambre ? »*

**Limites réelles (v1.2) :**
- ⚠ ESP32 requis pour le réel.
- ⚠ Lecture seule — pas de commande domo.

---

### 🌍 World (`world`)

**Groupe :** 🏠 Environnement

Actualités — brief monde/tech/énergie en français.

![World](../validation/screenshots/world.png)

**Étapes :**
1. Choisir catégorie → Brief.
2. Cache pour mode offline.

**Phrases à essayer :**
- *« Brief monde »*
- *« Actualités tech »*

**Limites réelles (v1.2) :**
- ⚠ Lecture seule.
- ⚠ Réseau pour refresh hors cache.

---

### 🚀 Autopilot (`autopilot`)

**Groupe :** 🚀 Agent & Ops

Mode autonome — file d'objectifs avec prudence.

![Autopilot](screenshots/03-mode-simple-autopilot.png)

**Étapes :**
1. Mode simple : cocher Mode autonome en haut.
2. Ou module Autopilot : ON → saisir objectif → Enqueue.
3. Kill-switch pour arrêt d'urgence.

**Phrases à essayer :**
- *« Active le mode autonome »*
- *« Génère une image puis enregistre-la »*

**Limites réelles (v1.2) :**
- ⚠ OFF par défaut.
- ⚠ ON = Trust=1 — supervision recommandée.

---

### 🧩 Skills (`skills`)

**Groupe :** 🚀 Agent & Ops

Compétences Ga-ia — catalogue SKILL.md local.

![Skills](../validation/screenshots/skills.png)

**Étapes :**
1. Rechercher par mot-clé.
2. Lire le corps SKILL.md.
3. Le chat injecte les skills matchées.

**Phrases à essayer :**
- *« Liste les skills »*
- *« Trouve une skill créative »*

**Limites réelles (v1.2) :**
- ⚠ Hub = consultation seule.
- ⚠ Exécution via chat.

---

### 🐋 Fleet (`fleet`)

**Groupe :** 🚀 Agent & Ops

Flotte d'agents — objectifs parallèles (avancé).

![Fleet](../validation/screenshots/fleet.png)

**Étapes :**
1. Saisir un objectif par ligne.
2. Enqueue fleet → activer Autopilot.

**Phrases à essayer :**
- *« L »*
- *« a »*
- *« n »*
- *« c »*
- *« e »*
- *«   »*
- *« u »*
- *« n »*
- *« e »*
- *«   »*
- *« f »*
- *« l »*
- *« o »*
- *« t »*
- *« t »*
- *« e »*
- *«   »*
- *« d »*
- *« ' »*
- *« a »*
- *« g »*
- *« e »*
- *« n »*
- *« t »*
- *« s »*

**Limites réelles (v1.2) :**
- ⚠ orca_spawn = Autopilot ON.
- ⚠ Forte conso CPU/RAM.

---

### 📦 Deploy (`deploy`)

**Groupe :** 🚀 Agent & Ops

Déploiement Openship — SSH/rsync (IT).

![Deploy](../validation/screenshots/deploy.png)

**Étapes :**
1. List / Status pour lecture.
2. Enqueue deploy → Autopilot ON pour exécution.

**Phrases à essayer :**
- *« Statut deploy »*
- *« Enqueue deploy gaia-opal »*

**Limites réelles (v1.2) :**
- ⚠ Deploy réel = Autopilot + SSH.
- ⚠ Try deploy UI bloqué.

---

### ⚙ Terminal (`terminal`)

**Groupe :** 🔧 Technique

Terminal outils — appel direct ToolRegistry.

![Terminal](../validation/screenshots/terminal.png)

**Étapes :**
1. Nom outil + args JSON.
2. Réponse ok/err structurée.

**Phrases à essayer :**
- *« !agenda_list »*
- *« !wifi_status »*

**Limites réelles (v1.2) :**
- ⚠ Outils mutatifs bloqués.
- ⚠ Non adapté aux enfants.

---

### 🕸 Code Graph (`codegraph`)

**Groupe :** 🔧 Technique

Graphe de code — impact avant merge.

![Code Graph](../validation/screenshots/codegraph.png)

**Étapes :**
1. Build graphe du repo.
2. Impact radius sur fichiers modifiés.

**Phrases à essayer :**
- *« I »*
- *« m »*
- *« p »*
- *« a »*
- *« c »*
- *« t »*
- *«   »*
- *« d »*
- *« e »*
- *«   »*
- *« a »*
- *« g »*
- *« e »*
- *« n »*
- *« t »*
- *« _ »*
- *« l »*
- *« o »*
- *« o »*
- *« p »*
- *« . »*
- *« p »*
- *« y »*

**Limites réelles (v1.2) :**
- ⚠ Analyse locale — ne modifie pas le code.
- ⚠ Orienté développeurs.

---

### 💚 Santé (`health`)

**Groupe :** 🔧 Technique

Santé du PC — CPU, RAM, disque, cluster.

![Santé](../validation/screenshots/health.png)

**Étapes :**
1. Diagnose pour snapshot instantané.
2. Telemetry pour nœuds cluster.

**Phrases à essayer :**
- *« Diagnostique mon PC »*
- *« Santé du cluster »*

**Limites réelles (v1.2) :**
- ⚠ Lecture seule.
- ⚠ Ne répare pas automatiquement.

---

### 🐙 GitHub (`github`)

**Groupe :** 🔧 Technique

GitHub — recherche repos open source.

![GitHub](../validation/screenshots/github.png)

**Étapes :**
1. search_repos avec mot-clé.
2. repo_info avec owner/repo.

**Phrases à essayer :**
- *« Cherche des repos RAG local »*
- *« Info repo ollama/ollama »*

**Limites réelles (v1.2) :**
- ⚠ Lecture API publique.
- ⚠ Pas de clone/push depuis l'app.

---

## 7. Trust et sécurité

| Niveau | Comportement |
|--------|--------------|
| **Trust=0** (défaut) | Mail, Wi-Fi, deploy bloqués depuis le chat |
| **Confirmation** | Dialogue + jeton pour actions sensibles |
| **Autopilot ON** | Trust=1 — certaines actions sans re-clic |
| **Kill-switch** | Arrêt d'urgence Autopilot |

![Mode autonome](screenshots/03-mode-simple-autopilot.png)

---

## 8. Commandes utiles

```bat
Lancer-GaiaOpal-Mode-Simple.bat    REM usage quotidien
Lancer-GaiaOpal-Mode-Expert.bat    REM 21 modules
Lancer-GaiaOpal-Avec-Ollama.bat    REM chat amélioré
scripts\Capture-All-Modules.bat     REM régénérer les screens
Lancer-Phase-Correction.bat        REM validation complète
```

**PDF associés :**
- `docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf` — **comparaison 21 modules**
- `docs/presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf` — tutoriel illustré
- `docs/presentation/exports/Gaia-Opal-Presentation-Famille.pdf` — guide maison
- `docs/presentation/exports/Gaia-Opal-Tuto-Modes.pdf` — cartographie modules

**Générer :**
```bat
Creer-Presentation-Ergonomie.bat
Creer-Tuto-Fonctionnement.bat
```

*Gaia-Opal v1.2 · Trust=0 · Offline-first · Août 2026*