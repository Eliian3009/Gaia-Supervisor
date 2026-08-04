# Intégrations Gaia (offline adapters)

Surface native : `python os.py native` / `gaia_opal.py` — **sans web**.

Registre runtime : `core.integrations_registry.list_integrations()`.

| ID | Source | Gaia | Status |
|----|--------|------|--------|
| pi | badlogic/pi-mono | skill `pi-harness` | wired |
| ruview | ruvnet/RuView | `ruview_bridge` + skill | sim |
| openship | oblien/openship | `openship_deploy` | sim (mutatif Autopilot) |
| code-review-graph | tirth8205/code-review-graph | `code_review_graph_bridge` | sim |
| i-have-adhd | ayghri/i-have-adhd | skill + toggle chat | wired |
| orca | stablyai/orca | `orca_orchestrator` | sim |
| omniroute | diegosouzapw/OmniRoute | `omniroute_local` + proxy | wired (Ollama/mesh) |
| mattpocock-skills | mattpocock/skills | `skills/engineering/*` | wired |
| worldmonitor | koala73/worldmonitor | `worldmonitor_feed` | sim |
| ai-agent-book | bojieli/ai-agent-book | skill `agent-formula` | wired |

## Trust

- **safe** : utilisable chat/manuel
- **manual_trust0** : confirm UI / HMAC hors Autopilot
- **autopilot_only** : mutatif autorisé sans confirm **uniquement** si Autopilot ON (chemin `agent_loop`)

## Hors scope

Clones complets WorldMonitor / OmniRoute / Orca / Openship ; providers cloud OmniRoute.
