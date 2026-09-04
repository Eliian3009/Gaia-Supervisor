# 📑 Index Documentation — Gaia-Supervisor (Gaia-OS / Gaia-Opal)

> **État projet réel** (vérifié 2026-08-13, branche `audit-coherence-v1`) :
> - **VERSION** : `1.0_Final`
> - **Apps** : **32** (`apps/registry.py` → `_APPS`)
> - **Outils ToolRegistry** : **523** (25 catégories, hash `1116b541b98f8260`)
> - **EXE** : `dist/Gaia-Opal-1.0_Final/` (41,7 Mo, boot smoke OK)
> - **Modules repo-wide** : 2025 fichiers `.py`, py_compile 100 % (harnais B1)
> - **Tests Connexion** : 10/10 verts

## 🗂️ Par thème

### 📌 Points d'entrée
| Doc | Rôle |
|-----|------|
| [`README.md`](../README.md) (racine) | Vue générale projet, principes, 30/32 apps, roadmap V1000-V1900 |
| [`docs/README.md`](README.md) | Index documentation technique |
| [`ETAT-PROJET.md`](../ETAT-PROJET.md) | Source de vérité état (versions, modules) |
| [`ARBORESCENCE-FONCTIONNELLE.md`](../ARBORESCENCE-FONCTIONNELLE.md) | Arborescence fonctionnelle (apps/kernel/modules/core) |

### 🏗️ Architecture & Core
`docs/ARCHITECTURE.md` · **[`ARCHITECTURE-DEVICES.md`](ARCHITECTURE-DEVICES.md)** · **[`PLAN-CONFIGURATION-3-DEVICES.md`](PLAN-CONFIGURATION-3-DEVICES.md)** · `docs/ENTRYPOINTS.md` · `docs/CONFIG.md` · `docs/INTEGRATIONS.md` · `docs/LEGACY.md` · `docs/LOCALAI-BACKEND.md` · `docs/GAIA-OS-SPACES-STACK.md` · `docs/HF-SPACES-AGENTS.md`

### 📱 Apps & Agents
`docs/APPS.md` · `docs/AGENTS-SPECIALISES.md` · `docs/AGENT-STACK.md` · `docs/EQUIPE-AGENTS.md` · `docs/AGENT-MEMORY-LAYERS.md` · `docs/AGENT-TRACES-DATASETS.md` · `docs/agents/` · `docs/agent-book/`

### 🎨 UI & UX
`docs/ROADMAP-UI-NOVICE-EXPERT.md` · `docs/COMPAGNON-VIVANT.md` · `docs/KNOWLEDGE.md` · `docs/USER-GUIDE.md`

### 🔐 Sécurité & Trust
`docs/TRUST-AND-SECURITY.md` · `security-audit-report.md` (racine) · `docs/V2-LLM-PIPELINES.md`

### 🚀 Roadmap & Releases
`docs/FEUILLE-DE-ROUTE-DEVELOPPEMENT.md` · `docs/PLAN-DEVELOPPEMENT-LONG-TERME.md` · `docs/PHASES-CORRECTION-LIMITES.md` · `docs/RELEASE-V1.1.1-DRAFT.md` · `docs/RELEASE-V1.2.0-OPAL.md` · `docs/RELEASE-v3.0.0-opal.md` · `docs/GETTING-STARTED.md` · `docs/BUILD-AND-INSTALL.md` · `docs/CHECKLIST-V1.0.1-WINDOWS.md` · `docs/CHECKLIST-V1.2.0-WINDOWS.md` · `docs/OAUTH-V1.1.md` · `docs/UNREAL-HERMES.md`

### 🗺️ Roadmap V-numériques
`docs/V1000-GAIAFINAL-ROADMAP.md` · **[`docs/V1000-V1900-CONSOLIDE.md`](V1000-V1900-CONSOLIDE.md)** (point d'entrée V1000-V1900) · `docs/V1300-ARCHITECTURE-FINALE.md` · `docs/V1450-LIVRABLES.md` · `docs/V600-blueprint.md` · `docs/V700-AUTONOMIE.md` · `docs/roadmap/` (16 volets) · CSVs V1300-V1900

### 🧹 Phases audit (branche audit-coherence-v1)
`docs/ROADMAP-DEFERREES.md` (Phase 8) · `docs/PHASE10-PACKAGING.md` · `docs/PHASE11-MODULES.md` · `docs/ROADMAP-PHASES-8-14.md` · `docs/RAPPORT-FINAL-PHASES-8-14.md` · `docs/ANALYSE-OLLAMA-RECONNECT.md`

### 📊 Audit / Qualité / Tests (racine)
`RAPPORT-AUDIT-QUALITE.md` · `AUDIT-CORE.md` · `UX_REPORT.md` · `TEST_LOG.md` · `VALIDATION-STRUCTURE.md` · `VALIDATION-STRUCTURE-v300-v500.md` · `FAMILLES-OUTILS.md` · `REGISTRE.md` · `RAPPORT-FUSION-AGENTS.md` · `RAPPORT_AGENT3_MODELES.md` · `RAPPORT-FAMILLES.md` · `CONVENTIONS.md`

### 🗄️ Archive (historique, non maintenu)
`docs/archive/` — docs des branches antérieures (Ga-ia-pro, cursor, reprise-zero, *-latest générés)

## ⚠️ Notes de ménage (2026-08-13)
- Les `*-latest.md` (générés auto) et docs de branches mortes déplacés vers `docs/archive/`.
- Chiffres corrigés : **32 apps** (était 21/24/30), **523 outils** (était 518), **v1.0_Final** (était v3.0.0-opal).
- `presence.py` volontairement NON committé (autre session).
