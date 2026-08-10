# Documentation Gaia-OS

**Version courante :** `v1.2.0-opal` (interface **minimaliste** · thème **Gaia Minimal** · **24 apps**)  
**Source de vérité statut :** [`ETAT-PROJET.md`](../ETAT-PROJET.md)

---

## Par où commencer ?

| Profil | Document | Contenu |
|--------|----------|---------|
| **Famille / débutant** | [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) | **Tutoriel complet** — chat, agents, savoir, 24 modules |
| **Agents spécialisés** | [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) | Les 7 agents (Savoir, Création, Système…) |
| **Centre d'intelligence** | [KNOWLEDGE.md](KNOWLEDGE.md) | Mémoriser, indexer, chercher |
| **Usage quotidien** | [MODE-NOVICE.md](tuto/MODE-NOVICE.md) | Pas à pas (référence complémentaire) |
| **Maison** | [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) | Ambiances legacy · compagnon vivant |
| **Entreprise / IT** | [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | Trust=0, Autopilot |
| **Développeur** | [ARCHITECTURE.md](ARCHITECTURE.md) · [APPS.md](APPS.md) | 24 apps · boot · registre |
| **Apprendre à coder** | [**formation/index.html**](formation/index.html) | Parcours développeur |

---

## Hiérarchie produit

| Nom | Rôle |
|-----|------|
| **Gaia-OS** | Noyau (`kernel/`), boot (`os.py`), services, ToolRegistry, config, cluster |
| **Gaia-Opal** | Interface bureau PyQt6 — **mode simple** (`GaiaMinimalShell`) + **mode expert** (24 apps) |
| **Gaia-Supervisor** | Nom historique du dépôt ; API web `supervisor.py` **opt-in** |
| **Ga-ia** | Persona / compagnon dans le chat — 7 agents spécialisés |

---

## Guides utilisateur

| Document | Contenu |
|----------|---------|
| [GETTING-STARTED.md](GETTING-STARTED.md) | Installation, lancement, prérequis |
| [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) | Tutoriel principal v1.2 — Markdown |
| [**guide-novice-minimal.html**](tuto/guide-novice-minimal.html) | **Tutoriel HTML** — même contenu, captures intégrées |
| [AGENTS-SPECIALISES.md](AGENTS-SPECIALISES.md) | 7 agents — quand les utiliser, exemples |
| [KNOWLEDGE.md](KNOWLEDGE.md) | Centre d'intelligence 🧠 |
| [APPS.md](APPS.md) | Les **24** applications détaillées |
| [TUTO-FONCTIONNEMENT.md](tuto/TUTO-FONCTIONNEMENT.md) | Tutoriel illustré (sections historiques + lien minimal) |
| [MODE-NOVICE.md](tuto/MODE-NOVICE.md) | Pas à pas mode simple & expert |
| [wasteland-premium.html](tuto/wasteland-premium.html) | Galerie thème Orange Rouille |
| [formation/](formation/index.html) | Parcours développeur |
| [tuto/screenshots/](tuto/screenshots/) | Captures historiques (NoviceHome) |
| [**validation/screenshots/minimal-ui/**](validation/screenshots/minimal-ui/) | **Captures interface minimaliste** |
| [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) | 11 ambiances (legacy `novice_home`) |
| [MODULES-UTILISATEUR.md](presentation/MODULES-UTILISATEUR.md) | Guide par module (Mermaid) |

---

## Présentations PDF

Index complet : [`presentation/exports/README.md`](presentation/exports/README.md)

| PDF | Pages | Note |
|-----|-------|------|
| Gaia-Opal-Presentation-Ergonomie.pdf | 15 | Comparaison ergonomie modules |
| Gaia-Opal-Tuto-Fonctionnement.pdf | 32 | *Peut montrer l'ancienne UI — voir GUIDE-NOVICE-MINIMAL* |
| Gaia-Opal-Presentation-Famille.pdf | 29 | Guide famille |
| Gaia-Opal-Presentation-Entreprise.pdf | 30 | Guide entreprise |
| Gaia-Opal-Modes-Novice-Expert.pdf | 6 | Modes UI |
| Gaia-Opal-Interfaces-21-modules.pdf | 32 | *21 modules — voir APPS.md pour 24* |

Design system : [DESIGN.md](presentation/DESIGN.md)

---

## Guides techniques

| Document | Contenu |
|----------|---------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Boot, couches, flux données |
| [ENTRYPOINTS.md](ENTRYPOINTS.md) | Points d'entrée et règles d'import |
| [CONFIG.md](CONFIG.md) | `GAIA_BASE`, `gaia.json`, variables d'environnement |
| [APPS.md](APPS.md) | Les **24** applications (`apps/registry.py`) |
| [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | Trust=0, jetons, Autopilot |
| [UNREAL-HERMES.md](UNREAL-HERMES.md) | Unreal Engine 5 × Hermes |
| [INTEGRATIONS.md](INTEGRATIONS.md) | 10 intégrations offline |
| [BUILD-AND-INSTALL.md](BUILD-AND-INSTALL.md) | EXE, MSI, installateur |
| [ROADMAP-UI-NOVICE-EXPERT.md](ROADMAP-UI-NOVICE-EXPERT.md) | Feuille de route UI |

---

## Code UI & ergonomie

| Fichier | Rôle |
|---------|------|
| `ui/gaia_minimal.py` | **Mode simple** — `GaiaMinimalShell` (chat + agents + savoir) |
| `ui_cube.py` | Wrapper `CubeHome` → minimal shell |
| `ui/novice_home.py` | Legacy — ambiances (non utilisé par défaut) |
| `core/specialist_agents.py` | 7 agents spécialisés |
| `core/knowledge.py` | Centre d'intelligence |
| `core/module_ergonomics.py` | Matrice 24 modules — tier, actions simples |
| `apps/base.py` | `GAIA_SIMPLE_UI`, `present_result`, `add_action_row` |
| `ui/themes.py` | 9 thèmes — défaut **Gaia Minimal** |

---

## Scripts Windows

| Script | Usage |
|--------|--------|
| **`Install-Gaia.bat`** | Installateur complet |
| `Lancer-GaiaOpal-Mode-Simple.bat` | **Mode simple** — chat Ga-ia (recommandé) |
| `Lancer-GaiaOpal-Mode-Expert.bat` | Mode expert — 24 modules |
| `Reset-UI-Mode-Simple.bat` | Réinitialise `ui_mode` → novice |
| `python scripts/capture_minimal_ui.py` | Captures interface minimaliste |
| `Lancer-Tests-GUI.bat` | Tests PyQt6 des 24 panneaux |

---

## Documents racine

| Fichier | Rôle |
|---------|------|
| `README.md` | Vue d'ensemble projet v1.2 |
| `CHANGELOG.md` | Historique versions |
| `TEST_LOG.md` | Journal de vérification |

## Documents historiques

Roadmaps archivées : [`archive/`](archive/README.md).
