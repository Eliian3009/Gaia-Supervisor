# Applications Gaia-Opal — 24 apps

**Version :** v1.2.0-opal · Registre : `apps/registry.py` · Ergonomie : `core/module_ergonomics.py`

| # | ID | Titre | Tier ergonomie | Mode simple |
|---|-----|-------|----------------|-------------|
| 1 | `cube` | Cube | 🟢 Quotidien | Accueil chat Ga-ia |
| 2 | `chat` | Chat | 🟢 Quotidien | ✓ chat-first |
| 3 | `agenda` | Agenda | 🟢 Quotidien | ✓ 2 clics |
| 4 | `files` | Fichiers | 🟢 Quotidien | ✓ chercher/indexer |
| 5 | `knowledge` | Savoir | 🟢 Quotidien | ✓ centre 🧠 + chat |
| 6 | `voice` | Voix | 🟢 Quotidien | ✓ parler |
| 7 | `world` | World | 🟢 Quotidien | ✓ brief |
| 8 | `dreams` | Rêves | 🎨 Créer | ✓ rêver/illustrer |
| 9 | `studio3d` | 3D | 🎨 Créer | ✓ générer STL |
| 10 | `imagegen` | Images | 🎨 Créer | ✓ générer image |
| 11 | `mail` | Courriel | 📬 Communication | confirmation Trust |
| 12 | `network` | Réseau | 📬 Communication | scanner/connecter |
| 13 | `home` | Maison | 🏠 Maison | ✓ lister/basculer |
| 14 | `sense` | Sense | 🏠 Maison | ✓ présence |
| 15 | `vision` | Vision | 🏠 Maison | ✓ caméras |
| 16 | `autopilot` | Autopilot | 🚀 Avancé | activer consciemment |
| 17 | `skills` | Skills | 🚀 Avancé | ✓ catalogue |
| 18 | `fleet` | Fleet | 🚀 Avancé | Autopilot requis |
| 19 | `deploy` | Deploy | 🚀 Avancé | IT uniquement |
| 20 | `terminal` | Terminal | 🔧 Technique | outils bruts |
| 21 | `codegraph` | Code Graph | 🔧 Technique | impact code |
| 22 | `health` | Santé | 🔧 Technique | ✓ diagnostiquer |
| 23 | `github` | GitHub | 🔧 Technique | ✓ chercher repos |
| 24 | `unreal` | Unreal | 🔧 Technique | pilotage UE |

> PDF comparaison (21 modules — à mettre à jour) : [`Gaia-Opal-Presentation-Ergonomie.pdf`](presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf)

---

## Groupes sidebar (mode expert — 5 groupes)

| Groupe | Apps |
|--------|------|
| 💬 **Parler & Créer** | chat, dreams, studio3d, voice, imagegen |
| 📅 **Quotidien** | agenda, mail, files, knowledge, network |
| 🏠 **Environnement** | home, sense, world, vision |
| 🚀 **Agent & Ops** | autopilot, skills, fleet, deploy |
| 🔧 **Technique** | terminal, codegraph, health, github, unreal |

Source : `EXPERT_NAV_GROUPS` dans `apps/registry.py` · accès rapide mode simple : `nav_groups_simple()` dans `core/module_ergonomics.py`

---

## Apps avec outils ToolRegistry

La plupart des panneaux appellent le registre via `BaseAppPanel.call_tool(name, **kwargs)`.

| App | Outils / modules |
|-----|------------------|
| knowledge | `query`, `index_docs` · centre d'intelligence local |
| imagegen | génération image qualité · `friendly_result` |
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
5. Test : `pytest tests/test_apps_smoke.py`

---

## Apps spéciales (hors dossier `apps/`)

| Module | Classe | Rôle |
|--------|--------|------|
| `ui/gaia_minimal.py` | `GaiaMinimalShell` | **Mode simple** — chat + agents + savoir |
| `ui_cube.py` | `CubeHome` | Wrapper accueil mode simple |
| `gaia_chat.py` | `GaiaChatPanel` | Chat Ga-ia + tools (mode expert) |
