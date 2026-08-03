# 📌 ETAT-PROJET — Ga-ia OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-08-03 — plan Opal interface + OS agentique livré (SIM cloud).*

## Architecture

| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services (config, gaia, agent_loop, auto_eval) | `os.py` |
| **Gaia-Opal** | Hub UI native (14 apps) | `gaia_opal.py` (via `os.py native`) |
| **apps/** | Apps user-space | `apps/registry.py` |
| **ToolRegistry** | ~136 outils | `kernel/tool.py` |
| **Cluster** | 2 nœuds RJ45 (`10.0.0.1` ↔ `10.0.0.2`) | `kernel/node.py` |

## ✅ Livré

- [x] Hub Opal 14 apps + Cube→nav Opal (plus de modales gaia_app)
- [x] Preview pane + chat `open_app_requested`
- [x] Wi‑Fi / BT SIM + force avec jeton HMAC (`core/confirm_tokens.py`)
- [x] Mail draft_id + confirm_token ; Terminal Trust=0
- [x] Boot kernel : **4 services** running
- [x] Chat intents + Ollama (fallback mots-clés)
- [x] `GAIA_BASE` = racine repo si env absente
- [x] Docs : `PLAN-DEV-OPAL.md`, `ANALYSE-FONCTIONNALITES.md`
- [x] **Maj1** kit LLM/RAG/Proxy : `Maj1/INJECT.md` + 7 modules (`inject_maj1.py` **7/7 OK**)
- [x] **Agent Skills** : `skills/*/SKILL.md` (format anthropics) + `core/skills.py` + outils `skills_*`

## ⏳ Suite (hors cloud)

- [ ] Validation Mini-PC Windows réelle (netsh / RJ45 up)
- [ ] OAuth Microsoft
- [ ] MCP autonomie poussée dans apps dédiées

## Preuves

Voir `TEST_LOG.md` (2026-08-03 plan-opal) — pytest **12 passed**.
