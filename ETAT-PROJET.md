# 📌 ETAT-PROJET — Gaia-OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-08-04 — v1.1.1-opal (dev) · Graph courriel complet · legacy stubs · v2 squelettes.*

## Architecture

| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services (config, gaia, agent_loop, auto_eval) | `os.py` |
| **Gaia-Opal** | Hub UI native **sans web** (21 apps, 3 colonnes) | `gaia_opal.py` (via `os.py native`) |
| **apps/** | Apps user-space | `apps/registry.py` |
| **Autopilot** | Queue goals + O‑R‑A‑V (policy autonomous) | `core/autopilot.py` + `modules/agent_loop.py` |
| **Integrations** | 10 adapters offline | `core/integrations_registry.py` + `docs/INTEGRATIONS.md` |
| **ToolRegistry** | ~151 outils modules | `kernel/tool.py` |
| **Cluster** | 2 nœuds RJ45 (`10.0.0.1` ↔ `10.0.0.2`) | `kernel/node.py` |

## ✅ Livré (v1.0.0-opal)

- [x] Hub Opal **21 apps** (Autopilot, Skills, Code Graph, Deploy, Sense, World, Fleet inclus)
- [x] UI 3 colonnes : sidebar · panneau · `ui/status_column.py`
- [x] Boot kernel sans web `:8001` par défaut
- [x] Réseau SIM / matériel réel + recovery forçage Trust=0
- [x] Courriel brouillons + SMTP chiffré ; placeholder OAuth v1.1
- [x] 10 intégrations offline (Pi, RuView, Openship, CRG, ADHD, Orca, OmniRoute, mattpocock, WorldMonitor, ai-agent-book)
- [x] Autopilot mode B : bypass Trust=0 **uniquement** sur `agent_loop` ; kill-switch `GAIA_AUTOPILOT=0`
- [x] `GAIA_BASE` portable (plus de `D:\Gaia` codé en dur dans la config centrale)
- [x] Legacy documenté (`legacy/`, `ui/DEPRECATED.md`) — suppression v1.1
- [x] Boucle relecture : 0 🔴 0 🟠 0 🟡 (`REVIEW-BOUCLE-latest.md`)
- [x] MSI Inno Setup + `Lancer-Tests-GUI.bat`

## ⏳ Suite (validation terrain — P0)

- [x] Courriel Graph v1.1.1 (boîte, lu/non-lu, reply/forward, badge)
- [x] Legacy stubs + archives `legacy/archived/`
- [x] Squelettes v2.0 + `scripts/phase_loop.py`
- [ ] **P0** `Lancer-Checklist-V1.0.1.bat` sur PC Puissance (24/24 bench + 3/3 smoke)
- [ ] **P0** Réseau RJ45 + Graph M365 réel
- [ ] Tags `v1.0.1-opal` puis `v1.1.1-opal` après terrain

## Documentation

Index : **`docs/README.md`** — guides GETTING-STARTED, ARCHITECTURE, CONFIG, APPS, BUILD, LEGACY.

## Preuves

`TEST_LOG.md` · `scripts/phase_loop.py` · tags : `v1.0.0-opal` (livré) · `v1.1.1-opal` (**draft** — voir `docs/RELEASE-V1.1.1-DRAFT.md`)
