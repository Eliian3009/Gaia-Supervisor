# Équipe d'agents Gaia-Opal

**Version :** v1.2.0-opal · Code : `core/agents/` · UI v3 : `ui/expert_sidebar.py`, `ui/gaia_minimal.py`

Ce document décrit l'**équipe des 7 agents UI**, leur ordre logique, la couverture des **24 apps** et le lien avec la sidebar expert et la pile backend.

---

## 1. Hiérarchie

```
                    ✨ Ga-ia (auto)
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
   🧠 Savoir        🎨 Création        📅 Quotidien
   mémoire/RAG     parler & créer      agenda/mail/maison
        │                 │                 │
        └────────┬────────┴────────┬────────┘
                 │                 │
            👁 Vision          ⚙ Système
         perception/monde    réseau/santé
                 │                 │
                 └────────┬────────┘
                          │
                      🚀 Ops
              autopilot/deploy/code/terminal
```

| # | ID | Nom | Rôle | Groupe sidebar principal |
|---|-----|-----|------|--------------------------|
| 0 | `auto` | ✨ Ga-ia | Routage automatique par mots-clés | — |
| 1 | `knowledge` | 🧠 Savoir | Mémoire, RAG, documents | 📅 Quotidien |
| 2 | `creative` | 🎨 Création | Chat, images, 3D, voix, rêves | 💬 Parler & Créer |
| 3 | `life` | 📅 Quotidien | Agenda, courriel, domotique | 📅 Quotidien + 🏠 Environnement |
| 4 | `vision` | 👁 Vision | Caméras, présence, briefs monde | 🏠 Environnement |
| 5 | `system` | ⚙ Système | Wi-Fi, Bluetooth, diagnostic, cluster | 📅 Quotidien + 🔧 Technique |
| 6 | `ops` | 🚀 Ops | Autopilot, deploy, dev, terminal | 🚀 Agent & Ops + 🔧 Technique |

---

## 2. Matrice agent ↔ apps (23 apps + shell)

| Agent | Apps couvertes | # |
|-------|----------------|---|
| ✨ **auto** | Routage vers tous les agents ci-dessous | — |
| 🧠 **Savoir** | `files`, `knowledge` | 2 |
| 🎨 **Création** | `chat`, `dreams`, `studio3d`, `voice`, `imagegen` | 5 |
| 📅 **Quotidien** | `agenda`, `mail`, `home` | 3 |
| 👁 **Vision** | `vision`, `sense`, `world` | 3 |
| ⚙ **Système** | `network`, `health` | 2 |
| 🚀 **Ops** | `autopilot`, `deploy`, `github`, `fleet`, `codegraph`, `terminal`, `skills`, `unreal` | 8 |
| 🧊 **(shell)** | `cube` — accueil mode simple, pas d'agent dédié | 1 |

**Total :** 23 apps routées + 1 shell = **24 apps** du registre.

---

## 3. Alignement sidebar expert (`EXPERT_NAV_GROUPS`)

| Groupe sidebar | Apps | Agent(s) principal(aux) |
|----------------|------|-------------------------|
| 💬 Parler & Créer | chat, dreams, studio3d, voice, imagegen | 🎨 Création |
| 📅 Quotidien | agenda, mail, files, knowledge, network | 📅 Quotidien + 🧠 Savoir + ⚙ Système |
| 🏠 Environnement | home, sense, world, vision | 👁 Vision + 📅 Quotidien |
| 🚀 Agent & Ops | autopilot, skills, fleet, deploy | 🚀 Ops |
| 🔧 Technique | terminal, codegraph, health, github, unreal | 🚀 Ops + ⚙ Système |

---

## 4. Pile backend (couches parallèles)

L'équipe UI (`specialist_agents`) coexiste avec d'autres routeurs — rôles distincts :

| Couche | Module | Agents / rôle | Quand |
|--------|--------|---------------|-------|
| **UI chat** | `core/specialist_agents.py` | 7 agents (tableau ci-dessus) | Mode simple, persona Ollama |
| **Routeur legacy** | `modules/gaia_agents.py` | cyber, vision, domotic, agenda, voice | Nemotron + modules P5 |
| **Boucle O-R-A-V** | `modules/agent_loop.py` | Ponts nommés (Sense, Deploy, Fleet…) | Autopilot goals |
| **Correction** | `core/phase_correction_agents.py` | stabilisation, materiel, hf_spaces… | CI / gate SIM |

### Pont gaia_agents ↔ specialist_agents

| gaia_agents (backend) | specialist_agents (UI) | Apps |
|-----------------------|------------------------|------|
| `cyber` | ⚙ Système | network |
| `vision` | 👁 Vision | vision |
| `domotic` | 📅 Quotidien | home |
| `agenda` | 📅 Quotidien | agenda |
| `voice` | 🎨 Création | voice |

---

## 5. Ordre du combo (mode simple)

L'ordre dans `AGENTS` suit le parcours utilisateur :

1. **Ga-ia** — défaut, détection auto
2. **Savoir** — mémoire (fondation)
3. **Création** — expression et média
4. **Quotidien** — organisation personnelle
5. **Vision** — perception environnement
6. **Système** — infrastructure locale
7. **Ops** — automatisation et technique avancée

---

## 6. Structure code

```
core/agents/
  auto.py        → Agent 0 ✨ Ga-ia
  knowledge.py   → Agent 1 🧠 Savoir
  creative.py    → Agent 2 🎨 Création
  life.py        → Agent 3 📅 Quotidien
  vision.py      → Agent 4 👁 Vision
  system.py      → Agent 5 ⚙ Système
  ops.py         → Agent 6 🚀 Ops
  team.py        → assemblage ordonné AGENTS
  coverage.py    → APP_AGENT_MAP, agent_for_app
  routing.py     → detect_agent, app_hints, resolve_app_id
  bridge.py      → pont gaia_agents backend
```

`core/specialist_agents.py` réexporte l'API pour compatibilité.

### Interface v3 (alignée équipe)

| Zone | Fichier | Comportement |
|------|---------|--------------|
| Sidebar expert | `ui/expert_sidebar.py` | 6 groupes par agent, rails colorés, quick pins (1/agent) |
| Centre | `ui/center_stage.py` | Badge agent + titre module visible |
| Inspecteur | `ui/insight_rail.py` | Onglets ⚡ État / 🎨 Créations thématisés (remplace `ui/inspector_column.py`) |
| Mode simple | `ui/gaia_minimal.py` | Rail pills colorées (7 agents) sous l'en-tête |
| Tokens | `ui/agent_tokens.py` | Couleurs et badges par agent |

Navigation : `core/agents/nav.py` (`agent_nav_groups`, `quick_pin_apps`).

## 7. API technique

```python
from core.agents import (
    AGENTS, APP_AGENT_MAP,
    detect_agent, get_agent, agent_for_app,
    apps_for_agent, uncovered_app_ids, system_prefix,
    app_hints, resolve_app_id,
)

agent = detect_agent("mémorise ce fait")          # → knowledge
agent = agent_for_app("terminal")                 # → ops
missing = uncovered_app_ids()                     # → [] si couverture complète
```

| Fonction | Usage |
|----------|-------|
| `detect_agent(text, forced)` | Routage par mots-clés ou agent forcé |
| `agent_for_app(app_id)` | Agent d'une app du registre |
| `apps_for_agent(agent_id)` | Apps couvertes par un agent |
| `uncovered_app_ids()` | Validation couverture registre |
| `system_prefix(agent)` | Persona injecté dans Ollama |

---

## 8. Voir aussi

- [`AGENTS-SPECIALISES.md`](AGENTS-SPECIALISES.md) — mots-clés et phrases types par agent
- [`APPS.md`](APPS.md) — catalogue des 24 modules
- [`AGENT-STACK.md`](AGENT-STACK.md) — pile Autopilot / agent_loop / gaia_agents
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — vue système v1.2
