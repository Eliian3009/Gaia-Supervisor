# 📌 ETAT-PROJET — Ga-ia OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-08-03 — OS agentique + 10 intégrations + Autopilot autonome.*

## Architecture

| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services (config, gaia, agent_loop, auto_eval) | `os.py` |
| **Gaia-Opal** | Hub UI native **sans web** (21 apps) | `gaia_opal.py` (via `os.py native`) |
| **apps/** | Apps user-space | `apps/registry.py` |
| **Autopilot** | Queue goals + O‑R‑A‑V (policy autonomous) | `core/autopilot.py` + `modules/agent_loop.py` |
| **Integrations** | 10 adapters offline | `core/integrations_registry.py` + `docs/INTEGRATIONS.md` |
| **ToolRegistry** | outils modules | `kernel/tool.py` |
| **Cluster** | 2 nœuds RJ45 (`10.0.0.1` ↔ `10.0.0.2`) | `kernel/node.py` |

## ✅ Livré

- [x] Hub Opal 21 apps (dont Autopilot, Skills, Code Graph, Deploy, Sense, World, Fleet)
- [x] UI personnalisée : brand Gaia/Ga-ia, thème défaut Gaia Crystal, badge Autopilot, identité Julien
- [x] 10 intégrations : Pi, RuView, Openship(oblien), CRG, i-have-adhd, Orca, OmniRoute local, mattpocock, WorldMonitor, ai-agent-book
- [x] Autopilot mode B : bypass Trust=0 **uniquement** sur chemin `agent_loop` ; audit + kill-switch (`GAIA_AUTOPILOT=0`)
- [x] Chat : `autopilot on/off`, `goal …`, `adhd on/off`
- [x] Maj1 + Agent Skills existants conservés

## ⏳ Suite (hors cloud)

- [ ] Validation Mini-PC Windows réelle (netsh / RJ45 up)
- [ ] Package `code-review-graph` réel si dispo
- [ ] ESP32 RuView live (au-delà du SIM)

## Preuves

Voir `TEST_LOG.md` (2026-08-03 integrations-10 + autopilot) — smoke **PASS**.
