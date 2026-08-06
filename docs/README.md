# Documentation Gaia-OS

**Version courante :** `1.1.1-opal` (**DRAFT** — voir [`RELEASE-V1.1.1-DRAFT.md`](RELEASE-V1.1.1-DRAFT.md))  
**Source de vérité statut :** [`ETAT-PROJET.md`](../ETAT-PROJET.md)

---

## Hiérarchie produit

| Nom | Rôle |
|-----|------|
| **Gaia-OS** | Noyau (`kernel/`), boot (`os.py`), services, ToolRegistry, config, cluster |
| **Gaia-Opal** | Interface bureau native PyQt6 — **21 apps**, 3 colonnes, sans web par défaut |
| **Gaia-Supervisor** | Nom historique du dépôt ; API web `supervisor.py` **opt-in** (`GAIA_ALLOW_WEB=1`) |
| **Ga-ia** | Persona / compagnon dans le chat |

---

## Guides

| Document | Contenu |
|----------|---------|
| [GETTING-STARTED.md](GETTING-STARTED.md) | Installation, lancement, prérequis |
| [**TUTO-FONCTIONNEMENT.md**](tuto/TUTO-FONCTIONNEMENT.md) | **Tutoriel illustré — 21 modules + screens** |
| [**tuto-fonctionnement.html**](tuto/tuto-fonctionnement.html) | Version HTML navigateur |
| [**MODE-NOVICE.md**](tuto/MODE-NOVICE.md) | Tutoriel pas à pas mode simple & expert |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Boot, couches, flux données |
| [ENTRYPOINTS.md](ENTRYPOINTS.md) | Points d'entrée et règles d'import |
| [CONFIG.md](CONFIG.md) | `GAIA_BASE`, `gaia.json`, variables d'environnement |
| [APPS.md](APPS.md) | Les 21 applications (`apps/registry.py`) |
| [**Présentation modules**](presentation/index.html) | **Visuels + logique utilisateur des 21 modules** |
| [**Interfaces 21 modules**](presentation/interfaces.html) | **Wireframes + tutoriels + Trust (code + alternatives)** |
| [MODULES-UTILISATEUR.md](presentation/MODULES-UTILISATEUR.md) | Guide Markdown par module (diagrammes Mermaid) |
| [DESIGN.md](presentation/DESIGN.md) | **Design system HTML/PDF** (tokens Gaia Crystal) |
| [presentation/trust_by_module.json](presentation/trust_by_module.json) | Trust par module — références code + effets opposés |
| [presentation/exports/](presentation/exports/README.md) | PDF (42 p.) + JPEG — exports imprimables |
| [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | Trust=0, jetons, Autopilot |
| [**PHASES-CORRECTION-LIMITES.md**](PHASES-CORRECTION-LIMITES.md) | **Plan phases correction limites v1.2→v2.5** |
| [**validation/screenshots/**](validation/screenshots/index.html) | **Captures 21 modules + galerie** |
| [INTEGRATIONS.md](INTEGRATIONS.md) | 10 intégrations offline |
| [BUILD-AND-INSTALL.md](BUILD-AND-INSTALL.md) | EXE, MSI, tests GUI |
| [LEGACY.md](LEGACY.md) | `gaia_app`, `supervisor`, `ui/main_window` |
| [CHECKLIST-V1.0.1-WINDOWS.md](CHECKLIST-V1.0.1-WINDOWS.md) | Validation terrain v1.0.1 |
| [OAUTH-V1.1.md](OAUTH-V1.1.md) | OAuth Microsoft Graph |
| [RELEASE-V1.1.1-DRAFT.md](RELEASE-V1.1.1-DRAFT.md) | **Draft tag v1.1.1-opal** (gates + commandes) |
| [V2-LLM-PIPELINES.md](V2-LLM-PIPELINES.md) | Squelettes LiteLLM / DSPy / Qdrant / LocalAI |
| [LOCALAI-BACKEND.md](LOCALAI-BACKEND.md) | LocalAI backend optionnel v2.0 (Puissance) |
| [AGENT-TRACES-DATASETS.md](AGENT-TRACES-DATASETS.md) | Datasets HF agent-traces + export Gaia |
| [HF-SPACES-AGENTS.md](HF-SPACES-AGENTS.md) | Spaces HF agents.md / MCP (cloud opt-in) |
| [GAIA-OS-SPACES-STACK.md](GAIA-OS-SPACES-STACK.md) | **Stack fonctionnelle 21 apps × Spaces** |
| [AGENT-MEMORY-LAYERS.md](AGENT-MEMORY-LAYERS.md) | Task Canvas + mémoire L0–L3 (v2.1) |
| [AGENT-STACK.md](AGENT-STACK.md) | Pile agent unique + réorg R1–R4 |

---

## Scripts Windows

| Script | Usage |
|--------|--------|
| `Lancer-GaiaOpal.bat` | Lance Gaia-Opal (`os.py native`) |
| `Creer-Bureau-Presentation.bat` | **Raccourcis Bureau** — interfaces + présentation 21 modules |
| `Lancer-Presentation-Interfaces.bat` | Ouvre `interfaces.html` (wireframes UI) |
| `Lancer-Presentation-Modules.bat` | Ouvre `index.html` (guide utilisateur) |
| `Lancer-GaiaOpal-Mode-Simple.bat` | **Mode simple** — interface chat (comme le PDF) |
| `Lancer-GaiaOpal-Mode-Expert.bat` | Mode expert — 21 modules groupés |
| `Reset-UI-Mode-Simple.bat` | Réinitialise `ui_mode` → novice |
| `scripts/Capture-Tuto-Screenshots.bat` | Régénère les captures `docs/tuto/screenshots/` |
| `Lancer-GaiaOpal-Avec-Ollama.bat` | + warmup Ollama |
| `Lancer-Tests-GUI.bat` | Tests PyQt6 des 21 panneaux |
| `Lancer-Benchmark.bat` | Boucle benchmark + relecture complète |
| `Lancer-Checklist-V1.0.1.bat` | Checklist v1.0.1 (benchmark + GUI + review) |
| `Lancer-Agent-Reorg.bat` | Audit réorg agents (manifest 21 apps) |
| `Lancer-Review-SIM.bat` | Relecture étendue (L5–L7 + backends réels) |
| `Lancer-Verify-Real-PC.bat` | Vérifie mode 100 % réel (Wi-Fi/BT windows) |
| `Lancer-Supervisor.bat` | **Legacy** — web :8001 (nécessite `GAIA_ALLOW_WEB=1`) |

---

## Documents racine

| Fichier | Rôle |
|---------|------|
| `README.md` | Vue d'ensemble projet |
| `CONVENTIONS.md` | Normes de code partagées |
| `REVIEW-BOUCLE-latest.md` | Dernière boucle de relecture |
| `REGISTRE.md` | Inventaire ToolRegistry |
| `TEST_LOG.md` | Journal de tests ad-hoc |

## Documents historiques

Roadmaps et dumps volumineux : [`archive/`](archive/README.md) (`ROADMAP*.md`, `CODE_PROJET_COMPLET*.md`).  
`FEUILLE-DE-ROUTE-EXEC.md` (si présent) décrit des phases antérieures (web-first, 14 apps).
