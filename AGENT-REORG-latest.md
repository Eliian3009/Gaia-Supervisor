# Audit réorganisation — Gaia-Opal (agents)

**Généré :** 2026-08-05 15:52 UTC  
**Script :** `scripts/agent_reorg_audit.py`  
**Manifest :** `config/gaia_apps_manifest.json`  

## Alignement 21 apps

- **Aligné :** ✅ oui  
- **Registry :** 21 apps  

## Couches agent

| Couche | Module | Rôle |
|--------|--------|------|
| `autopilot` | `core/autopilot.py` | Policy + file goals + Trust=0 bypass agent_loop |
| `agent_loop` | `modules/agent_loop.py` | Boucle O-R-A-V (Observer → Reason → Act → Verify) |
| `gaia_agents` | `modules/gaia_agents.py` | Routeur intent → cyber/vision/domotic/agenda/voice |
| `orca` | `modules/orca_orchestrator.py` | Fan-out parallèle goals (Fleet) |
| `skills` | `core/skills.py` | Catalogue SKILL.md offline + pont Jarvis |
| `task_canvas` | `modules/task_canvas.py` | Mémoire court terme agent (v2.1) |
| `tool_registry` | `kernel/tool.py` | ~151 outils modules — fallback agent_loop |

## Ponts agent_loop

- Code : `['crg_build', 'crg_impact', 'integrations_status', 'omniroute', 'openship_deploy', 'openship_list', 'openship_status', 'orca_spawn', 'ruview_claim_check', 'ruview_presence', 'worldmonitor_brief']`  
- Manifest : `['crg_build', 'crg_impact', 'integrations_status', 'omniroute', 'openship_deploy', 'openship_list', 'openship_status', 'orca_spawn', 'ruview_claim_check', 'ruview_presence', 'worldmonitor_brief']`  
- ✅ Ponts synchronisés  

## Apps par statut

| Statut | Apps |
|--------|------|
| ok | agenda, autopilot, chat, cube, dreams, github, health, home, mail, skills, terminal, voice |
| partial | files, network, studio3d, vision |
| sim | codegraph, deploy, fleet, sense, world |

## Relecture SIM

- **review_loop --sim :** ✅ PASS  
```
Rapport écrit : /workspace/REVIEW-BOUCLE-latest.md
```

## Prochaines actions (agents)

1. `python scripts/agent_reorg_audit.py` après chaque lot de réorg
2. Skill `gaia-reorg` — procédure O-R-A-V réorganisation
3. Doc `docs/AGENT-STACK.md` — pile agent unique
4. M2 : suppression legacy (`gaia_app`, `main_window`) après P0 terrain
5. Lot R2 fait — docs historiques dans `docs/archive/`

## Workflow O-R-A-V réorg

| Phase | Agent / humain | Outil |
|-------|----------------|-------|
| Observer | Inventaire apps + legacy | `agent_reorg_audit.py` |
| Raisonner | Prioriser M2 / manifest / doc | `skills/gaia-reorg` |
| Agir | Patch ciblé, pas big-bang | `legacy/review-tools/apply_review.py` |
| Vérifier | review SIM + benchmark | `Lancer-Review-SIM.bat` |
