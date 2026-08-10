# 📌 ETAT-PROJET — Gaia-OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-08-10 — v1.2.0-opal · interface minimaliste · 24 apps · centre d'intelligence.*

## Architecture

| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services (config, gaia, agent_loop, auto_eval) | `os.py` |
| **Gaia-Opal** | UI native **mode simple + expert** (24 apps) | `gaia_opal.py` (via `os.py native`) |
| **Mode simple** | Chat Ga-ia, 7 agents, savoir 🧠, suggestions | `ui/gaia_minimal.py` (`GaiaMinimalShell`) |
| **Mode expert** | 24 modules · `ExpertSidebar` (284 px) + `CenterStage` | `gaia_opal.py` + `apps/registry.py` |
| **Agents** | Routage Savoir / Création / Système / Vision / Quotidien / Ops | `core/specialist_agents.py` |
| **Savoir** | Mémoire + RAG + ingest unifiés | `core/knowledge.py` |
| **Ergonomie** | Comparaison modules, vue simplifiée panneaux | `core/module_ergonomics.py` |
| **Thème défaut** | Gaia Minimal (9 thèmes cyclables) | `ui/themes.py` |
| **Autopilot** | Queue goals + O‑R‑A‑V (policy autonomous) | `core/autopilot.py` + `modules/agent_loop.py` |
| **ToolRegistry** | ~151 outils modules | `kernel/tool.py` |

## ✅ Livré (v1.2.0-opal — interface minimaliste)

- [x] **GaiaMinimalShell** — chat unique, 7 agents, centre d'intelligence 🧠
- [x] **24 apps** — knowledge, imagegen, unreal ajoutés au registre
- [x] **Thème Gaia Minimal** par défaut
- [x] **NL savoir** — ajouter, chercher, indexer via chat
- [x] **Docs utilisateur** — `GUIDE-NOVICE-MINIMAL.md`, `AGENTS-SPECIALISES.md`, `KNOWLEDGE.md`
- [x] **Mode expert** — 5 groupes sidebar, panneaux `GAIA_SIMPLE_UI`
- [x] **Validation** — tests 24 panneaux · `TEST_LOG.md`

## ✅ Livré (v1.2.0-opal — précédent)

- [x] **Mode simple** — chat, bulles, caméra/micro, suggestions, Autopilot toggle
- [x] **Refonte UI expert** — `ExpertSidebar` + `CenterStage`
- [x] **11 ambiances** compagnon vivant (`COMPANION_VIBES`) — legacy `novice_home`
- [x] **PDF présentations** — Ergonomie (15 p.), Tuto fonctionnement (32 p.), Famille (29 p.), Entreprise (30 p.)
- [x] **Captures** — 21 modules + mode simple (`docs/validation/screenshots/`)
- [x] **Validation** — `Lancer-Phase-Correction.bat` · tests ergonomie + modules
- [x] **Build versionné** — `Gaia-Opal-1.2.0-opal.exe` · MSI · version visible UI + `VERSION`

## ✅ Livré (v1.0.0 → v1.1.1)

- [x] Hub Opal **21 apps** · UI 3 colonnes expert
- [x] Boot kernel sans web `:8001` par défaut
- [x] Réseau SIM / matériel réel + recovery Trust=0
- [x] Courriel Graph v1.1.1 (boîte, lu/non-lu, reply/forward)
- [x] 10 intégrations offline · Autopilot mode B · MSI Inno Setup

## ⏳ Suite (validation terrain — P0)

- [ ] **P0** `Lancer-Checklist-V1.0.1.bat` sur PC Puissance (24/24 bench + 3/3 smoke)
- [ ] **P0** Réseau RJ45 + Graph M365 réel
- [ ] Tags `v1.1.1-opal` puis `v1.2.0-opal` après terrain

## Présentations (consultation)

| PDF | Rôle |
|-----|------|
| `Gaia-Opal-Presentation-Ergonomie.pdf` | **Comparaison 21 modules** — point d'entrée famille |
| `Gaia-Opal-Tuto-Fonctionnement.pdf` | Tutoriel illustré pas à pas |
| `Gaia-Opal-Presentation-Famille.pdf` | Guide maison + limites réelles |
| `Gaia-Opal-Presentation-Entreprise.pdf` | Guide entreprise + Trust |

Générer : `Creer-Presentation-Ergonomie.bat` · `Creer-Tuto-Fonctionnement.bat`

## Documentation

Index : **`docs/README.md`** — guides GETTING-STARTED, TUTO-FONCTIONNEMENT, COMPAGNON-VIVANT, ergonomie.

## Preuves

`TEST_LOG.md` · `PHASE-CORRECTION-latest.md` · `docs/validation/screenshots/`
