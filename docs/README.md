# Documentation Gaia-OS

**Version fichier :** `1.0_Final` ([`VERSION`](../VERSION)) — le README historique de `main` parlait aussi de `v11.0.0` / `v1.2`.  
**Source de vérité statut :** [`ETAT-PROJET.md`](../ETAT-PROJET.md) · **README produit :** [`../README.md`](../README.md)  
**Réseau / IPs / ports :** [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md)

`README.en.md` est lié dans l’index historique de `main` : **fichier absent** de `origin/main`.

---

## Par où commencer ?

Index repris de `main`. Les PDF `presentation/exports/` et `formation/exports/` **ne sont pas** dans ce checkout (le README d’export existe : [`presentation/exports/README.md`](presentation/exports/README.md)). Les PNG de `docs/validation/screenshots/` **sont** versionnés.

| Profil | Document | PDF (si généré localement) |
|--------|----------|----------------------------|
| **Famille / débutant** | [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) · [HTML](tuto/guide-novice-minimal.html) | [Ergonomie PDF](presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf) |
| **Usage quotidien** | [MODE-NOVICE.md](tuto/MODE-NOVICE.md) | [Tuto fonctionnement PDF](presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf) |
| **Maison** | [COMPAGNON-VIVANT.md](COMPAGNON-VIVANT.md) | [Guide famille PDF](presentation/exports/Gaia-Opal-Presentation-Famille.pdf) |
| **Entreprise / IT** | [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | [Guide entreprise PDF](presentation/exports/Gaia-Opal-Presentation-Entreprise.pdf) |
| **Développeur** | [ARCHITECTURE.md](ARCHITECTURE.md) · [APPS.md](APPS.md) · [ENTRYPOINTS.md](ENTRYPOINTS.md) · [CONFIG.md](CONFIG.md) | [Interfaces PDF](presentation/exports/Gaia-Opal-Interfaces-21-modules.pdf) |
| **Apprendre à coder** | [**formation/index.html**](formation/index.html) | [Formation PDF](formation/exports/Gaia-Formation-Developpeur-Complet.pdf) |

---

## Hiérarchie produit

| Nom | Rôle |
|-----|------|
| **Gaia-OS** | Noyau (`kernel/`), boot (`os.py`), services, ToolRegistry, config, cluster |
| **Gaia-Opal** | Interface bureau PyQt6 — **mode simple** (chat + 7 agents) + **mode expert** (**34** apps, `apps/registry.py`) |
| **Gaia-Supervisor** | Nom historique du dépôt ; API web `supervisor.py` **opt-in** |
| **Ga-ia** | Persona / compagnon dans le chat |

Cibles OS du **même** dépôt : **Windows** (PC-Puissance) et **Linux / Omarchy** (Mini-PC cluster, tablette, clone). Ce n’est pas Windows-only.

---

## Guides utilisateur

Table reprise de `main` (fichiers présents).

| Document | Contenu |
|----------|---------|
| [**REPRISE-ZERO.md**](REPRISE-ZERO.md) | Baseline depuis `main` |
| [**AGENTS-SPECIALISES.md**](AGENTS-SPECIALISES.md) | 7 agents |
| [**KNOWLEDGE.md**](KNOWLEDGE.md) | Centre d'intelligence |
| [**GUIDE-NOVICE-MINIMAL.md**](tuto/GUIDE-NOVICE-MINIMAL.md) | Tutoriel interface minimaliste |
| [GETTING-STARTED.md](GETTING-STARTED.md) | Installation, lancement Windows **et** Omarchy |
| [**RESEAU-ET-COMM.md**](RESEAU-ET-COMM.md) | IPs, ports, RJ45, bus, env |
| [**PUBLICATION.md**](PUBLICATION.md) | Publication GitHub — encore en attente |
| [**TUTO-FONCTIONNEMENT.md**](tuto/TUTO-FONCTIONNEMENT.md) | Tutoriel illustré (chiffres « 21 modules » **obsolètes**) |
| [**MODE-NOVICE.md**](tuto/MODE-NOVICE.md) | Mode simple & expert |
| [**wasteland-premium.html**](tuto/wasteland-premium.html) | Galerie thème Orange Rouille |
| [**formation/**](formation/index.html) | Parcours développeur |
| [**COMPAGNON-VIVANT.md**](COMPAGNON-VIVANT.md) | Ambiances compagnon |
| [**validation/screenshots/**](validation/screenshots/index.html) | Galerie 34 apps |

---

## Guides techniques

| Document | Contenu |
|----------|---------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Couches, modes UI, chat, savoir, kernel |
| [ENTRYPOINTS.md](ENTRYPOINTS.md) | Points d'entrée |
| [CONFIG.md](CONFIG.md) | `GAIA_BASE`, `gaia.json`, env |
| [APPS.md](APPS.md) | Les **34** applications (`apps/registry.py`) — pas « 24 » |
| [TESTS.md](TESTS.md) | Commandes pytest |
| [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | Trust=0 |
| [PHASES-CORRECTION-LIMITES.md](PHASES-CORRECTION-LIMITES.md) | Plan phases |
| [INTEGRATIONS.md](INTEGRATIONS.md) | Intégrations offline |
| [BUILD-AND-INSTALL.md](BUILD-AND-INSTALL.md) | EXE / installateur (build non validé ici) |
| [../installer/README-INSTALLATION.md](../installer/README-INSTALLATION.md) | Installateur |
| [UNREAL-HERMES.md](UNREAL-HERMES.md) | Unreal × Hermes |
| [ROADMAP-UI-NOVICE-EXPERT.md](ROADMAP-UI-NOVICE-EXPERT.md) | Feuille de route UI |
| [OAUTH-V1.1.md](OAUTH-V1.1.md) | OAuth Microsoft Graph |
| [V2-LLM-PIPELINES.md](V2-LLM-PIPELINES.md) | LiteLLM / DSPy / Qdrant |
| [../deploy/README.md](../deploy/README.md) | Plan 4 devices (scripts non exécutés) |
| [roadmap/ROADMAP-DEV-2026.md](roadmap/ROADMAP-DEV-2026.md) | **Plan produit actif** (sept. 2026, 6 surfaces) |
| [roadmap/README.md](roadmap/README.md) | Index 100 volumes (historique `main`) |

---

## Code ergonomie & compagnon

| Fichier | Rôle |
|---------|------|
| `core/module_ergonomics.py` | Matrice modules — tier, complexité, actions simples |
| `core/companion_vibes.py` | Ambiances + suggestions |
| `ui/novice_home.py` | Interface mode simple |
| `apps/base.py` | `GAIA_SIMPLE_UI`, `present_result`, `add_action_row` |

---

## Scripts de lancement (présents dans le git)

| Script | OS | Usage |
|--------|-----|--------|
| **`Install-Gaia.bat`** | Windows | Installateur (wrapper → `installer/`) |
| `Lancer-GaiaOpal.bat` | Windows | Boot via `_boot.bat` |
| `Lancer-GaiaOpal-Mode-Simple.bat` | Windows | `GAIA_FORCE_UI_MODE=novice` |
| `Lancer-GaiaOpal-Mode-Expert.bat` | Windows | `GAIA_FORCE_UI_MODE=expert` |
| `Lancer-GaiaOpal-Standalone.bat` | Windows | Mesh coupé |
| `scripts/launch-gaia-opal.sh` | Linux / Omarchy | `gaia_opal_run.py` |
| `scripts/launch-gaia-opal-standalone.sh` | Linux / Omarchy | `GAIA_STANDALONE=1` |
| `scripts/launchers/setup/creer-presentation-ergonomie.bat` | Windows | PDF ergonomie (si WeasyPrint) |
| `scripts/launchers/setup/creer-tuto-fonctionnement.bat` | Windows | PDF tuto |

Cités dans l’index `main` mais **absents** de ce checkout : `Lancer-Tests-GUI.bat`, `Reset-UI-Mode-Simple.bat`, `Lancer-Phase-Correction.bat`, `Creer-Presentation-Ergonomie.bat` à la racine.

---

## Documents racine

| Fichier | Rôle |
|---------|------|
| `README.md` | Vue d'ensemble (calée sur `main` + corrections factuelles) |
| `VERSION` | `1.0_Final` |
| `LICENSE` | MIT |
| `SECURITY.md` | Signalement |
| `ETAT-PROJET.md` | Santé mesurée (ajout PR, pas sur `main`) |
| `CONTRIBUTING.md` | Setup développeur (ajout PR) |
| `TEST_LOG.md` | Journal d’audit |

Absents à la racine (liés par l’ancien `docs/README.md` de `main`) : `CHANGELOG.md`, `FEUILLE-DE-ROUTE.md`, `REVIEW-BOUCLE-latest.md`. Équivalents : [`roadmap/FEUILLE-DE-ROUTE.md`](roadmap/FEUILLE-DE-ROUTE.md), [`archive/REVIEW-BOUCLE-latest.md`](archive/REVIEW-BOUCLE-latest.md).

## Documents historiques

Roadmaps archivées : [`archive/`](archive/README.md).  
Tuto v1.0 : [`tuto/TUTO-GAIA-OS-OPAL.md`](tuto/TUTO-GAIA-OS-OPAL.md) → `TUTO-FONCTIONNEMENT.md`.
