# Applications Gaia-Opal — 21 apps

**Version :** v1.2.0-opal · Registre : `apps/registry.py` · Ergonomie : `core/module_ergonomics.py`

| # | ID | Titre | Tier ergonomie | Mode simple |
|---|-----|-------|----------------|-------------|
| 1 | `cube` | Cube | 🟢 Quotidien | Accueil chat Ga-ia |
| 2 | `chat` | Chat | 🟢 Quotidien | ✓ chat-first |
| 3 | `agenda` | Agenda | 🟢 Quotidien | ✓ 2 clics |
| 4 | `files` | Fichiers | 🟢 Quotidien | ✓ chercher/indexer |
| 5 | `voice` | Voix | 🟢 Quotidien | ✓ parler |
| 6 | `world` | World | 🟢 Quotidien | ✓ brief |
| 7 | `dreams` | Rêves | 🎨 Créer | ✓ rêver/illustrer |
| 8 | `studio3d` | 3D | 🎨 Créer | ✓ générer STL |
| 9 | `mail` | Courriel | 📬 Communication | confirmation Trust |
| 10 | `network` | Réseau | 📬 Communication | scanner/connecter |
| 11 | `home` | Maison | 🏠 Maison | ✓ lister/basculer |
| 12 | `sense` | Sense | 🏠 Maison | ✓ présence |
| 13 | `vision` | Vision | 🏠 Maison | ✓ caméras |
| 14 | `autopilot` | Autopilot | 🚀 Avancé | activer consciemment |
| 15 | `skills` | Skills | 🚀 Avancé | ✓ catalogue |
| 16 | `fleet` | Fleet | 🚀 Avancé | Autopilot requis |
| 17 | `deploy` | Deploy | 🚀 Avancé | IT uniquement |
| 18 | `terminal` | Terminal | 🔧 Technique | outils bruts |
| 19 | `codegraph` | Code Graph | 🔧 Technique | impact code |
| 20 | `health` | Santé | 🔧 Technique | ✓ diagnostiquer |
| 21 | `github` | GitHub | 🔧 Technique | ✓ chercher repos |

> PDF comparaison : [`Gaia-Opal-Presentation-Ergonomie.pdf`](presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf)

---

## Groupes sidebar (mode expert — 5 groupes)

| Groupe | Apps |
|--------|------|
| 💬 **Parler & Créer** | chat, dreams, studio3d, voice |
| 📅 **Quotidien** | agenda, mail, files, network |
| 🏠 **Environnement** | home, sense, world, vision |
| 🚀 **Agent & Ops** | autopilot, skills, fleet, deploy |
| 🔧 **Technique** | terminal, codegraph, health, github |

Source : `EXPERT_NAV_GROUPS` dans `apps/registry.py` · accès rapide mode simple : `nav_groups_simple()` dans `core/module_ergonomics.py`

---

## Groupes fonctionnels (legacy)

| Groupe | Apps |
|--------|------|
| **Hub & agent** | cube, chat, autopilot, skills, terminal |
| **Dev & déploiement** | codegraph, deploy, github |
| **SIM / intégrations** | sense, world, fleet |
| **Quotidien** | agenda, mail, files, dreams |
| **Système** | network, health, vision, voice, home |
| **Création** | studio3d |

---

## Apps avec outils ToolRegistry

La plupart des panneaux appellent le registre via `BaseAppPanel.call_tool(name, **kwargs)`.

Exemples notables :

| App | Outils / modules |
|-----|------------------|
| network | `wifi_scan`, `wifi_connect`, `bt_scan`, `bt_pair`… |
| mail | `draft`, `confirm_send`, `save_credentials` |
| terminal | accès direct à tout outil enregistré |
| chat | function-calling `<<TOOL:…>>` via Ollama |

Catalogue détaillé : `apps/tool_catalog.py`, `REGISTRE.md`

---

## Ajouter une app

1. Créer `apps/monapp/panel.py` héritant de `BaseAppPanel`
2. Ajouter un `AppSpec` dans `apps/registry.py`
3. Entrée dans `core/module_ergonomics.py` (tier, actions simples)
4. Optionnel : outils dans `modules/` (auto-découverts)
5. Test : `Lancer-Tests-GUI.bat` ou `pytest tests/test_apps_smoke.py`

---

## Apps spéciales (hors dossier `apps/`)

| Module | Classe | Rôle |
|--------|--------|------|
| `ui/novice_home.py` | `NoviceHome` | **Mode simple** — chat Ga-ia |
| `ui_cube.py` | `CubeHome` | Accueil mode simple (wrapper `NoviceHome`) |
| `gaia_chat.py` | `GaiaChatPanel` | Chat Ga-ia + tools (mode expert) |
