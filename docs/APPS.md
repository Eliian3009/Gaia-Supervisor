# Applications Gaia-Opal — 34 apps

**Version :** `1.0_Final` · Registre : `apps/registry.py` (`_APPS`, 34 entrées) · Ergonomie : `core/module_ergonomics.py`

> Source de vérité : `apps/registry.py`. Liste alignée sur le registre courant — **34 apps**.

| # | ID | Titre | Icône | Description |
|---|-----|-------|-------|-------------|
| 1 | `cube` | Cube | 🧊 | Accueil Ga-ia — interface minimaliste |
| 2 | `gaia_hub` | Ga-ia | ✨ | Chat, modèle et mode auto |
| 3 | `creation_hub` | Création | 🎨 | Hub création multimédia |
| 4 | `connection_hub` | Connexion | 📶 | Wi-Fi, Bluetooth, USB |
| 5 | `settings` | Paramètres | ⚙ | Sync comptes et métadonnées |
| 6 | `notes` | Bloc-notes | 📝 | Notes locales |
| 7 | `contacts` | Contacts | 👤 | Carnet d'adresses |
| 8 | `chat` | Chat | 💬 | Conversation avec Ga-ia |
| 9 | `autopilot` | Autopilot | 🚀 | File d'objectifs autonome |
| 10 | `skills` | Skills | 🧩 | Compétences / outils |
| 11 | `plugins` | Plugins | 🧰 | Extensions |
| 12 | `codegraph` | Code Graph | 🕸 | Graphe de code |
| 13 | `deploy` | Deploy | 📦 | Déploiement |
| 14 | `sense` | Sense | 📡 | Capteurs / présence |
| 15 | `world` | World | 🌍 | Brief monde |
| 16 | `fleet` | Fleet | 🐋 | Gestion de flotte |
| 17 | `files` | Fichiers | 📁 | Chercher / indexer |
| 18 | `knowledge` | Savoir | 🧠 | Centre d'intelligence |
| 19 | `terminal` | Terminal | ⚙ | Terminal intégré |
| 20 | `agenda` | Calendrier | 📅 | Agenda |
| 21 | `network` | Réseau | 🌐 | Scan / connexion réseau (Trust) |
| 22 | `mail` | Courriel | ✉ | Courriel (Trust) |
| 23 | `unreal` | Unreal | 🎮 | Pilotage Unreal Engine |
| 24 | `dreams` | Rêves | 💭 | Rêver / illustrer |
| 25 | `imagegen` | Images | 🖼 | Génération d'images |
| 26 | `health` | Santé | 💚 | Tableau de bord santé |
| 27 | `system` | Système | 🖥 | Panneau système |
| 28 | `github` | GitHub | 🐙 | Intégration GitHub |
| 29 | `vision` | Vision | 👁 | Vision / caméra |
| 30 | `voice` | Voix | 🔊 | Assistant vocal |
| 31 | `home` | Maison | 🏠 | Domotique |
| 32 | `studio3d` | 3D | 🧊 | Génération STL |
| 33 | `pentest_hub` | Pentest Hub | 🔐 | Audit local (Trust=0) |
| 34 | `rag` | Documents RAG | 📚 | Indexation et recherche sémantique locale |

## Niveaux d'usage (ergonomie)

| Tier | Exemples | Usage |
|------|----------|-------|
| 🟢 **Quotidien** | Chat, Agenda, Fichiers, Voix, World | Chat ou 1–2 clics |
| 🎨 **Créer** | Rêves, 3D, Images, Création | Créativité — 2–3 clics |
| 📬 **Communication** | Courriel, Réseau | Confirmation Trust requise |
| 🏠 **Maison** | Maison, Sense, Vision | Environnement & capteurs |
| 🚀 **Avancé** | Autopilot, Skills, Fleet, Deploy | Autopilot recommandé |
| 🔧 **Technique** | Terminal, Code Graph, Santé, GitHub, Système | IT / développeurs |

## Chat en langage courant

Phrases du type *« scan wifi »*, *« ouvre le courriel »*, *« montre mon agenda »* sont routées vers les outils correspondants :
- Routeur : [`core/nl_intents.py`](core/nl_intents.py)
- Intégration chat : [`gaia_chat.py`](gaia_chat.py)
- Autopilot : [`modules/agent_loop.py`](modules/agent_loop.py)
