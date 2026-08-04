# Applications Gaia-Opal — 21 apps

Registre : `apps/registry.py` · Factory : `build_panel(app_id)` · Base : `apps/base.py`

| # | ID | Titre | Description | Icône |
|---|-----|-------|-------------|-------|
| 1 | `cube` | Cube | Dashboard central | 🧊 |
| 2 | `chat` | Chat | Conversation avec Ga-ia | 💬 |
| 3 | `autopilot` | Autopilot | File d'objectifs autonome | 🚀 |
| 4 | `skills` | Skills | Hub Agent Skills | 🧩 |
| 5 | `codegraph` | Code Graph | Impact radius code | 🕸 |
| 6 | `deploy` | Deploy | Openship SIM | 📦 |
| 7 | `sense` | Sense | RuView présence SIM | 📡 |
| 8 | `world` | World | Briefs WorldMonitor SIM | 🌍 |
| 9 | `fleet` | Fleet | Orca multi-goals | 🐋 |
| 10 | `files` | Fichiers | RAG documents et snapshots | 📁 |
| 11 | `terminal` | Terminal | Appel direct ToolRegistry | ⚙ |
| 12 | `agenda` | Agenda | Planification quotidienne | 📋 |
| 13 | `network` | Réseau | Wi‑Fi et Bluetooth | 🌐 |
| 14 | `mail` | Courriel | Brouillons et envoi confirmé | ✉ |
| 15 | `studio3d` | 3D | Génération STL | 🧊 |
| 16 | `dreams` | Rêves | Rêves de Gaia et illustration | 💭 |
| 17 | `health` | Santé | Diagnostic système | 💚 |
| 18 | `github` | GitHub | Recherche et métadonnées repo | 🐙 |
| 19 | `vision` | Vision | Caméras et seuil facial | 👁 |
| 20 | `voice` | Voix | Audio local et synthèse vocale | 🔊 |
| 21 | `home` | Maison | Domotique locale | 🏠 |

---

## Groupes fonctionnels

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
3. Optionnel : outils dans `modules/` (auto-découverts)
4. Test : `Lancer-Tests-GUI.bat` ou `pytest tests/test_apps_smoke.py`

---

## Apps spéciales (hors dossier `apps/`)

| Module | Classe | Rôle |
|--------|--------|------|
| `ui_cube.py` | `CubeHome` | Cube 3D — navigation vers les apps |
| `gaia_chat.py` | `GaiaChatPanel` | Chat Ga-ia + tools |
