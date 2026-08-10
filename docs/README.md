# Documentation Gaia-OS

**Version courante :** `v1.2.0-opal` (UI friendly · thème **Orange Rouille** · surfaces homogènes)  
**Source de vérité statut :** [`ETAT-PROJET.md`](../ETAT-PROJET.md)

---

## Par où commencer ?

| Profil | Document | PDF |
|--------|----------|-----|
| **Famille / débutant** | [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) · [HTML](tuto/guide-novice-minimal.html) | [Ergonomie PDF](presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) |
| **Usage quotidien** | [MODE-NOVICE.md](tuto/MODE-NOVICE.md) | [Tuto fonctionnement PDF](presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) |
| **Maison** | [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) | [Guide famille PDF](presentation/exports/Gaia-Opal-Presentation-Famille.pdf) |
| **Entreprise / IT** | [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | [Guide entreprise PDF](presentation/exports/Gaia-Opal-Presentation-Entreprise.pdf) |
| **Développeur** | [ARCHITECTURE.md](ARCHITECTURE.md) · [APPS.md](APPS.md) · [ENTRYPOINTS.md](ENTRYPOINTS.md) | [Interfaces PDF](presentation/exports/Gaia-Opal-Interfaces-21-modules.pdf) |
| **Apprendre à coder** | [**formation/index.html**](formation/index.html) | [Formation PDF](formation/exports/Gaia-Formation-Developpeur-Complet.pdf) |

---

## Hiérarchie produit

| Nom | Rôle |
|-----|------|
| **Gaia-OS** | Noyau (`kernel/`), boot (`os.py`), services, ToolRegistry, config, cluster |
| **Gaia-Opal** | Interface bureau PyQt6 — **mode simple** (chat + 7 agents) + **mode expert** (24 apps) |
| **Gaia-Supervisor** | Nom historique du dépôt ; API web `supervisor.py` **opt-in** |
| **Ga-ia** | Persona / compagnon dans le chat — ambiances « compagnon vivant » |

---

## Guides utilisateur

| Document | Contenu |
|----------|---------|
| [**REPRISE-ZERO.md**](REPRISE-ZERO.md) | **Baseline officielle** — état validé depuis `main` |
| [**AGENTS-SPECIALISES.md**](AGENTS-SPECIALISES.md) | **7 agents** — routage, mots-clés, apps liées |
| [**EQUIPE-AGENTS.md**](EQUIPE-AGENTS.md) | **Équipe agents** — matrice apps × sidebar × backend |
| [**KNOWLEDGE.md**](KNOWLEDGE.md) | **Centre d'intelligence** — mémoire, RAG, ingest |
| [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) | **Tutoriel interface minimaliste** — 7 agents, savoir, 24 modules |
| [**guide-novice-minimal.html**](tuto/guide-novice-minimal.html) | Même guide en HTML autonome |
| [GETTING-STARTED.md](GETTING-STARTED.md) | Installation, lancement, prérequis |
| [**TUTO-FONCTIONNEMENT.md**](tuto/TUTO-FONCTIONNEMENT.md) | **Tutoriel illustré — 21 modules + screens** |
| [**tuto-fonctionnement.html**](tuto/tuto-fonctionnement.html) | Version HTML navigateur |
| [**MODE-NOVICE.md**](tuto/MODE-NOVICE.md) | Pas à pas mode simple & expert |
| [**wasteland-premium.html**](tuto/wasteland-premium.html) | **Galerie visuelle — thème Orange Rouille** |
| [**formation/**](formation/index.html) | **Parcours développeur** — [HTML](formation/index.html) · [PDF](formation/exports/Gaia-Formation-Developpeur-Complet.pdf) |
| [**tuto/screenshots/**](tuto/screenshots/) | Captures 01–06 (modes simple & expert) |
| [**COMPAGNON-VIVANT.md**](COMPAGNON-VIVANT.md) | **11 ambiances · usages marché → Gaia local** |
| [**presentation-ergonomie.html**](presentation/presentation-ergonomie.html) | **Comparaison ergonomique 21 modules** |
| [MODULES-UTILISATEUR.md](presentation/MODULES-UTILISATEUR.md) | Guide par module (Mermaid) |
| [**validation/screenshots/**](validation/screenshots/index.html) | Galerie captures modules expert |
| [**validation/screenshots/minimal-ui/**](validation/screenshots/minimal-ui/index.html) | **Galerie interface minimaliste** |

---

## Présentations PDF

Index complet : [`presentation/exports/README.md`](presentation/exports/README.md)

| PDF | Pages | Génération |
|-----|-------|------------|
| **Gaia-Opal-Presentation-Ergonomie.pdf** | 15 | `Creer-Presentation-Ergonomie.bat` |
| **Gaia-Opal-Tuto-Fonctionnement.pdf** | 32 | `Creer-Tuto-Fonctionnement.bat` |
| Gaia-Opal-Presentation-Famille.pdf | 29 | `scripts\Build-Audience-Presentations.bat` |
| Gaia-Opal-Presentation-Entreprise.pdf | 30 | idem |
| Gaia-Opal-Modes-Novice-Expert.pdf | 6 | `scripts\Build-Modes-HTML.bat` |
| Gaia-Opal-Interfaces-21-modules.pdf | 32 | `scripts\Build-Interfaces-HTML.bat` |

Design system : [DESIGN.md](presentation/DESIGN.md) · données : `modules_tutorials.json`, `trust_by_module.json`

---

## Guides techniques

| Document | Contenu |
|----------|---------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | **Architecture v1.2** — couches, modes UI, chat, savoir, kernel |
| [ENTRYPOINTS.md](ENTRYPOINTS.md) | Points d'entrée et règles d'import |
| [CONFIG.md](CONFIG.md) | `GAIA_BASE`, `gaia.json`, variables d'environnement |
| [APPS.md](APPS.md) | Les **24** applications (`apps/registry.py`) |
| [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | Trust=0, jetons, Autopilot |
| [**PHASES-CORRECTION-LIMITES.md**](PHASES-CORRECTION-LIMITES.md) | Plan phases correction limites v1.2→v2.5 |
| [INTEGRATIONS.md](INTEGRATIONS.md) | 10 intégrations offline |
| [BUILD-AND-INSTALL.md](BUILD-AND-INSTALL.md) | EXE, MSI, installateur complet |
| [../installer/README-INSTALLATION.md](../installer/README-INSTALLATION.md) | **Installateur Ga-ia** — prérequis, Ollama, FFmpeg |
| [**UNREAL-HERMES.md**](UNREAL-HERMES.md) | **Unreal Engine 5 × Hermes** — coder UE via Gaia |
| [ROADMAP-UI-NOVICE-EXPERT.md](ROADMAP-UI-NOVICE-EXPERT.md) | Feuille de route UI v1.2 |
| [OAUTH-V1.1.md](OAUTH-V1.1.md) | OAuth Microsoft Graph |
| [V2-LLM-PIPELINES.md](V2-LLM-PIPELINES.md) | Squelettes LiteLLM / DSPy / Qdrant |

---

## Code ergonomie & compagnon

| Fichier | Rôle |
|---------|------|
| `core/module_ergonomics.py` | Matrice 21 modules — tier, complexité, actions simples |
| `core/companion_vibes.py` | 11 ambiances + suggestions + mapping modules |
| `ui/novice_home.py` | Interface mode simple |
| `apps/base.py` | `GAIA_SIMPLE_UI`, `present_result`, `add_action_row` |

---

## Scripts Windows

| Script | Usage |
|--------|--------|
| **`Install-Gaia.bat`** | **Installateur complet** — Python, Ollama, FFmpeg, config |
| `Lancer-GaiaOpal-Mode-Simple.bat` | **Mode simple** — chat Ga-ia (recommandé) |
| `Lancer-GaiaOpal-Mode-Expert.bat` | Mode expert — 21 modules groupés |
| `Reset-UI-Mode-Simple.bat` | Réinitialise `ui_mode` → novice |
| `Creer-Presentation-Ergonomie.bat` | **PDF comparaison ergonomique** |
| `Creer-Tuto-Fonctionnement.bat` | **PDF tutoriel illustré** |
| `Creer-Bureau-Presentation.bat` | Raccourcis Bureau + copies PDF |
| `Lancer-Phase-Correction.bat` | Validation phases + 21 modules |
| `scripts/Capture-All-Modules.bat` | Régénère captures validation |
| `Lancer-Tests-GUI.bat` | Tests PyQt6 des 21 panneaux |
| `Lancer-GaiaOpal.bat` | Lance Gaia-Opal (`os.py native`) |

---

## Documents racine

| Fichier | Rôle |
|---------|------|
| `README.md` | Vue d'ensemble projet v1.2 |
| `CHANGELOG.md` | Historique — section `[1.2.0-opal]` |
| `FEUILLE-DE-ROUTE.md` | Jalons versions |
| `REVIEW-BOUCLE-latest.md` | Dernière boucle de relecture |

## Documents historiques

Roadmaps archivées : [`archive/`](archive/README.md).  
*Tuto v1.0 obsolète :* [`tuto/TUTO-GAIA-OS-OPAL.md`](tuto/TUTO-GAIA-OS-OPAL.md) → voir `TUTO-FONCTIONNEMENT.md`.
