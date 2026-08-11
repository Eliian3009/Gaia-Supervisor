# 📌 ETAT-PROJET — Gaia-OS / Gaia-Opal (source de vérité)

*Dernière MAJ : 2026-08-11 — v2.9.0-opal · V151-V201 (mémoire, auto, sécurité, marketplace, API, multi-user, entreprise, HA, pentest, RGPD, monitoring, i18n, PWA, onboarding, comportemental, 2FA, offline, API v2, L10n, chiffrement, plugins vérifiés, audit, docs, **orchestration multi-modèles locale V201**) · suite verte.*

## Architecture

| Couche | Rôle | Entry |
|--------|------|-------|
| **Gaia-OS** | Boot kernel + services (config, gaia, agent_loop, auto_eval) | `os.py` |
| **Gaia-Opal** | UI native **mode simple + expert** (24 apps) | `gaia_opal.py` (via `os.py native`) |
| **Mode simple** | Chat Ga-ia, 7 agents, centre d'intelligence 🧠 | `ui/gaia_minimal.py` → `GaiaMinimalShell` |
| **Mode expert** | 24 modules · `ExpertSidebar` (284 px) + `CenterStage` | `gaia_opal.py` + `apps/registry.py` |
| **Ergonomie** | Comparaison modules, vue simplifiée panneaux | `core/module_ergonomics.py` |
| **Compagnon vivant** | 11 ambiances + suggestions | `core/companion_vibes.py` |
| **Autopilot** | Queue goals + O‑R‑A‑V (policy autonomous) | `core/autopilot.py` + `modules/agent_loop.py` |
| **ToolRegistry** | ~151 outils modules | `kernel/tool.py` |

## ✅ Livré (v2.0.0-opal)

- [x] **Mode simple** — chat, bulles, caméra/micro, suggestions, Autopilot toggle
- [x] **Mode expert** — 5 groupes sidebar, 24 panneaux, inspecteur fusionné (État + Créations)
- [x] **Mode simple v2** — chat plein écran, combo agents, tiroirs 🧠/📷
- [x] **Refonte UI expert** — `ExpertSidebar` (accès rapide, filtre, 284 px) + `CenterStage` (fil d'Ariane, chrome module)
- [x] **11 ambiances** compagnon vivant (`COMPANION_VIBES`)
- [x] **Ergonomie** — `module_ergonomics.py`, panneaux `GAIA_SIMPLE_UI`, accès rapide
- [x] **PDF présentations** — Ergonomie (15 p.), Tuto fonctionnement (32 p.), Famille (29 p.), Entreprise (30 p.)
- [x] **Captures** — 21 modules + mode simple (`docs/validation/screenshots/`)
- [x] **Validation** — `Lancer-Phase-Correction.bat` · tests ergonomie + modules
- [x] **Build versionné** — `Gaia-Opal-2.0.0-opal.exe` · MSI · version visible UI + `VERSION`

## ✅ Livré (v1.0.0 → v1.1.1)

- [x] Hub Opal **21 apps** · UI 3 colonnes expert
- [x] Boot kernel sans web `:8001` par défaut
- [x] Réseau SIM / matériel réel + recovery Trust=0
- [x] Courriel Graph v1.1.1 (boîte, lu/non-lu, reply/forward)
- [x] 10 intégrations offline · Autopilot mode B · MSI Inno Setup

## ⏳ Suite (validation terrain — P0)

- [x] **Gate A SIM/CI** — phase_correction 0 échec · bench 26/26 · pytest 165+10 · tag `v1.2.0-opal`
- [x] **Gate B Windows** — `Lancer-Checklist-V1.2.0.bat` sections 2, 4, 5, 6 (réseau RJ45 + Graph M365 réel)
- [x] Build MSI `Gaia-Opal-Setup-2.0.0-opal.exe` (243 Mo, lzma2/ultra64 — fix .iss `ed8b6ed` : defines imbriqués + flag Tasks)
- [x] **V141 CI locale** — hook `scripts/pre-push` (bloque push si py_compile/pytest échoue) : test cassant bloqué en réel, push sain `0c3f98e` poussé
- [x] **V140 Plugins tiers** — manifest.json obligatoire + sandbox permissions (fs_read défaut), plugin exemple `meteo_plugin` chargé dans ToolRegistry réel, panneau UI « Plugins » (groupe Quotidien), tests 8/8, push `0cb2736`
- [x] **V114 Studio 3D** — scène → rendu offline vérifié en réel : daemon CadQuery chaud → STL watertight (520 triangles) → PNG trimesh 13 Ko en 23 s
- [x] **Release v2.0.0-opal** — V130-V150 : distillation routage (90% sans LLM), LoRA (ppl 47.7→5.7), plugins sandbox, SDK, observabilité, backup/restore, profils, règles auto, accès mobile ; **suite 100% verte (276 passed, 2 xfailed documentés)** — tag `v2.0.0-opal`
- [x] **V151-V179** — épisodique (V151), ordonnanceur prédictif (V152), Ga-ia proactive (V153), feedback→LLM (V154), planification autonome (V155), sécurité audit Trust=0 (V157), multilingue FR/EN (V158), installer 1 clic (V159), routing multi-modèle (V165), feedback→LoRA (V162), mémoire unifiée (V167), auto-diagnostic (V168), code auto-revu (V169), benchmark continu (V170), marketplace (V171), API publique (V172), skills communautaires (V173), intégrations tierces (V174), webhooks (V175), multi-utilisateur (V176), garde-fous Trust (V177), export données (V178), docs auto (V179) — tous tests 5/5
- [x] **V201** — Orchestration multi-modèles locale (V201) : route GPU (PC Puissance RTX 4070Ti)/CPU (Mini-PC Ryzen9)/cloud (OpenRouter fallback) par intent, fallback en cascade, Trust=0 (cloud que si clé openrouter_key), routing_profiles dans gaia.json, intégré à orca_orchestrator._route_one — tests 5/5

- [x] **Release v2.10.0-opal** — V191-V201 consolidés, orchestration locale multi-modèles, cohérence version 2.9.0-opal → prochaine release 3.0.0-opal
- [x] **Release v2.9.0-opal** — V151-V200 consolidés, 50 jalons livrés, cohérence version 2.9.0-opal, suite verte — tag `v2.9.0-opal`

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
