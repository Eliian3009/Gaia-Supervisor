# Applications Gaia-Opal — 24 apps

**Version :** v1.2.0-opal · Registre : `apps/registry.py` · Manifest : `config/gaia_apps_manifest.json` · Ergonomie : `core/module_ergonomics.py`

Gaia-Opal expose **24 applications** en mode expert, plus l'**accueil Cube** (chat minimal) en mode simple.

---

## Tableau complet

| # | ID | Titre | Tier | Groupe expert | Chat NL (exemples) |
|---|-----|-------|------|---------------|---------------------|
| 1 | `cube` | Cube | 🟢 Quotidien | *(mode simple)* | Tout depuis le chat |
| 2 | `chat` | Chat | 🟢 Quotidien | Parler & Créer | Conversation libre |
| 3 | `dreams` | Rêves | 🎨 Créer | Parler & Créer | « Fais un rêve », « Illustre » |
| 4 | `studio3d` | 3D | 🎨 Créer | Parler & Créer | « Objet 3D : … » |
| 5 | `voice` | Voix | 🟢 Quotidien | Parler & Créer | « Dis bonjour » |
| 6 | `imagegen` | Images | 🎨 Créer | Parler & Créer | « Génère une image de… » |
| 7 | `agenda` | Agenda | 🟢 Quotidien | Quotidien | « Mon agenda », « Ajoute… » |
| 8 | `mail` | Courriel | 📬 Communication | Quotidien | « Rédige un mail » *(Trust)* |
| 9 | `files` | Fichiers | 🟢 Quotidien | Quotidien | « Cherche dans mes docs » |
| 10 | `knowledge` | Savoir | 🟢 Quotidien | Quotidien | « Ajoute au savoir… » |
| 11 | `network` | Réseau | 📬 Communication | Quotidien | « Scanne le wifi » |
| 12 | `home` | Maison | 🏠 Maison | Environnement | « Liste domotique » |
| 13 | `sense` | Sense | 🏠 Maison | Environnement | « Présence salon » |
| 14 | `world` | World | 🟢 Quotidien | Environnement | « Brief monde » |
| 15 | `vision` | Vision | 🏠 Maison | Environnement | « Liste caméras » |
| 16 | `autopilot` | Autopilot | 🚀 Avancé | Agent & Ops | `autopilot on/off` |
| 17 | `skills` | Skills | 🚀 Avancé | Agent & Ops | « Liste skills » |
| 18 | `fleet` | Fleet | 🚀 Avancé | Agent & Ops | « Lance flotte » |
| 19 | `deploy` | Deploy | 🚀 Avancé | Agent & Ops | « Statut deploy » |
| 20 | `terminal` | Terminal | 🔧 Technique | Technique | `!nom_outil` |
| 21 | `codegraph` | Code Graph | 🔧 Technique | Technique | « Impact code » |
| 22 | `health` | Santé | 🔧 Technique | Technique | « Diagnostic système » |
| 23 | `github` | GitHub | 🔧 Technique | Technique | « Cherche repo github » |
| 24 | `unreal` | Unreal | 🎨 Créer | Technique | « Statut Unreal » |

---

## Groupes sidebar (mode expert)

Source : `EXPERT_NAV_GROUPS` dans `apps/registry.py`

| Groupe | Apps |
|--------|------|
| 💬 **Parler & Créer** | chat, dreams, studio3d, voice, **imagegen** |
| 📅 **Quotidien** | agenda, mail, files, **knowledge**, network |
| 🏠 **Environnement** | home, sense, world, vision |
| 🚀 **Agent & Ops** | autopilot, skills, fleet, deploy |
| 🔧 **Technique** | terminal, codegraph, health, github, **unreal** |

---

## Mode simple vs mode expert

| Aspect | Mode simple | Mode expert |
|--------|-------------|-------------|
| **Shell** | `GaiaMinimalShell` (`ui/gaia_minimal.py`) | `ExpertSidebar` + `CenterStage` |
| **Entrée** | Chat unique + agents + 🧠 | Sidebar 24 modules |
| **Cube** | Écran d'accueil | Masqué |
| **Chat** | Intégré au shell minimal | Module Chat séparé (sélecteur modèle) |
| **Savoir** | Panneau 🧠 latéral | Module Savoir |
| **Thème défaut** | Gaia Minimal | Gaia Minimal (9 thèmes cyclables) |

Wrapper : `ui_cube.py` → `CubeHome` → `GaiaMinimalShell`

---

## Détail par module

### 💬 Parler & Créer

#### Chat (`chat`)
Conversation Ga-ia avec sélecteur de modèle Ollama, function-calling `<<TOOL:…>>`, historique bulles classiques.

#### Rêves (`dreams`)
Cycles oniriques texte + illustration locale. Actions : Rêver, Dernier, Illustrer, Historique.

#### 3D (`studio3d`)
Génération STL à partir d'une description. Module `gaia_3d`.

#### Voix (`voice`)
Synthèse vocale locale (TTS). Saisir un texte → Parler.

#### Images (`imagegen`) — **nouveau v1.2**
Génération d'images locale haute qualité : presets (cinéma, photo, onirique…), enrichissement LLM, seed, résolution 512/768/1024. Module `image_gen` + `image_quality`.

---

### 📅 Quotidien

#### Agenda (`agenda`)
Tâches, rappels, overview journée. Outils : `agenda_list`, `agenda_add`, `overview`.

#### Courriel (`mail`)
Brouillons + envoi **uniquement après confirmation** (Trust=0). OAuth Microsoft Graph optionnel — voir `docs/OAUTH-V1.1.md`.

#### Fichiers (`files`)
RAG documents : indexer, chercher, snapshots. Outils : `query`, `index_docs`.

#### Savoir (`knowledge`) — **nouveau v1.2**
Centre d'intelligence unifié. Voir [`KNOWLEDGE.md`](KNOWLEDGE.md).

#### Réseau (`network`)
Scan Wi-Fi / Bluetooth, connexion avec confirmation. Mode SIM sans matériel.

---

### 🏠 Environnement

#### Maison (`home`)
Domotique locale — lister et basculer appareils (Trust=0).

#### Sense (`sense`)
Présence pièce via RuView (SIM). Pas de caméra requise.

#### World (`world`)
Briefs actualités WorldMonitor (SIM, cache local).

#### Vision (`vision`)
Caméras live, reconnaissance faciale, seuil configurable.

---

### 🚀 Agent & Ops

#### Autopilot (`autopilot`)
File d'objectifs autonome. Toggle **Auto** en mode simple. Politique + kill switch.

#### Skills (`skills`)
Catalogue `skills/*.md` — règles injectées dans le contexte Ga-ia.

#### Fleet (`fleet`)
Agents Orca parallèles multi-goals. Requiert Autopilot.

#### Deploy (`deploy`)
Enqueue déploiement Openship (SIM).

---

### 🔧 Technique

#### Terminal (`terminal`)
Appel direct de tout outil du ToolRegistry. Réservé power-users.

#### Code Graph (`codegraph`)
Graphe de dépendances code, rayon d'impact.

#### Santé (`health`)
Diagnostic CPU, disque, services, snapshot cluster.

#### GitHub (`github`)
Recherche repos, métadonnées (offline-first avec cache).

#### Unreal (`unreal`) — **nouveau v1.2**
Pilotage Unreal Engine 5 × Hermes : statut pont, génération C++ (Ollama), revue Hermes, écriture **Trust=0**, build UBT, PIE. Voir [`UNREAL-HERMES.md`](UNREAL-HERMES.md).

---

## Apps spéciales (hors `apps/`)

| Module | Classe | Rôle |
|--------|--------|------|
| `ui/gaia_minimal.py` | `GaiaMinimalShell` | **Mode simple** — chat + agents + savoir |
| `ui_cube.py` | `CubeHome` | Wrapper accueil → `GaiaMinimalShell` |
| `gaia_chat.py` | `GaiaChatPanel` | Chat mode expert |
| `ui/novice_home.py` | `NoviceHome` | **Legacy** — ambiances (non utilisé par défaut) |

---

## Ergonomie (`GAIA_SIMPLE_UI=1`)

Par défaut, chaque panneau expert affiche :

- Gros boutons d'action (`add_action_row`)
- Résultat en **français simple** (`friendly_result`)
- Détails JSON repliables (`▸ Détails techniques`)
- Sections avancées masquées derrière « ＋ Options avancées »

Référence : `apps/base.py` · PDF : [`Gaia-Opal-Presentation-Ergonomie.pdf`](presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf)

---

## Ajouter une app

1. Créer `apps/monapp/panel.py` héritant de `BaseAppPanel`
2. Ajouter un `AppSpec` dans `apps/registry.py`
3. Entrée dans `core/module_ergonomics.py` et `core/module_validation.py`
4. Optionnel : outils dans `modules/` (auto-découverts)
5. Régénérer le manifest : `python -c "from core.gaia_apps_manifest import save_manifest; save_manifest()"`
6. Test : `pytest tests/test_apps_smoke.py tests/test_modules_validation.py`

---

## Voir aussi

- [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) — tutoriel utilisateur
- [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) — 7 agents
- [KNOWLEDGE.md](KNOWLEDGE.md) — centre d'intelligence
- [`config/gaia_apps_manifest.json`](../config/gaia_apps_manifest.json) — intégrations HF, gaps
