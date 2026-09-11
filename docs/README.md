# Documentation Gaia-OS / Gaia-Opal

**Version canonique :** `1.0_Final` ([`VERSION`](../VERSION))  
**Statut mesuré :** [`ETAT-PROJET.md`](../ETAT-PROJET.md) · **README produit :** [`../README.md`](../README.md)

---

## Par où commencer ?

| Profil | Document |
|--------|----------|
| **Vue d’ensemble** | [README.md](../README.md) (validé vs code, 2026-09-11) |
| **Famille / débutant** | [GUIDE-NOVICE-MINIMAL.md](tuto/GUIDE-NOVICE-MINIMAL.md) · [HTML](tuto/guide-novice-minimal.html) |
| **Installation** | [GETTING-STARTED.md](GETTING-STARTED.md) · [installer/README-INSTALLATION.md](../installer/README-INSTALLATION.md) |
| **Développeur** | [ARCHITECTURE.md](ARCHITECTURE.md) · [APPS.md](APPS.md) · [ENTRYPOINTS.md](ENTRYPOINTS.md) · [CONFIG.md](CONFIG.md) |
| **Sécurité** | [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) |
| **Formation HTML** | [formation/index.html](formation/index.html) |

Les PDF sous `presentation/exports/` et `formation/exports/` **ne sont pas présents** dans ce checkout. Les PNG de `docs/validation/screenshots/` **sont** versionnés (34 apps).

---

## Hiérarchie produit

| Nom | Rôle |
|-----|------|
| **Gaia-OS** | Noyau (`kernel/`), boot (`os.py`), services, ToolRegistry |
| **Gaia-Opal** | Interface bureau PyQt6 — 34 apps (`apps/registry.py`) |
| **Gaia-Supervisor** | Nom historique du dépôt ; API web `supervisor.py` **opt-in** |
| **Ga-ia** | Persona / compagnon dans le chat |

Cibles OS du **même** dépôt : **Windows** (PC-Puissance) et **Linux / Omarchy** (Mini-PC, tablette). Réseau / ports / bus : [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md).

---

## Guides (fichiers présents)

| Document | Contenu |
|----------|---------|
| [GETTING-STARTED.md](GETTING-STARTED.md) | Installation / lancement |
| [ENTRYPOINTS.md](ENTRYPOINTS.md) | Points d’entrée |
| [CONFIG.md](CONFIG.md) | `GAIA_BASE`, `gaia.json`, ports |
| [RESEAU-ET-COMM.md](RESEAU-ET-COMM.md) | IPs, ports, RJ45/Wi-Fi, bus, env, Windows vs Omarchy |
| [APPS.md](APPS.md) | **34** applications |
| [TESTS.md](TESTS.md) | Commandes pytest |
| [TRUST-AND-SECURITY.md](TRUST-AND-SECURITY.md) | Trust=0 |
| [BUILD-AND-INSTALL.md](BUILD-AND-INSTALL.md) | EXE / installateur (build non validé ici) |
| [PUBLICATION.md](PUBLICATION.md) | Publication GitHub — encore en attente |
| [UNREAL-HERMES.md](UNREAL-HERMES.md) | Pont Unreal (optionnel) |
| [deploy/README.md](../deploy/README.md) | Plan 4 devices (scripts non exécutés) |

Anciens chiffres « 21 modules » / « 24 apps » dans des tutos : **obsolètes** — le registre compte **34** apps.

---

## Scripts de lancement (présents)

| Script | OS | Rôle |
|--------|-----|------|
| `Install-Gaia.bat` | Windows | Installateur (wrapper → `installer/`) |
| `Lancer-GaiaOpal.bat` | Windows | Boot unique via `_boot.bat` |
| `Lancer-GaiaOpal-Mode-Simple.bat` | Windows | `GAIA_FORCE_UI_MODE=novice` |
| `Lancer-GaiaOpal-Mode-Expert.bat` | Windows | `GAIA_FORCE_UI_MODE=expert` |
| `Lancer-GaiaOpal-Standalone.bat` | Windows | Mesh coupé, Ollama localhost |
| `scripts/launch-gaia-opal.sh` | Linux / Omarchy | `gaia_opal_run.py` |
| `scripts/launch-gaia-opal-standalone.sh` | Linux / Omarchy | Mesh coupé (`GAIA_STANDALONE=1`) |

---

## Documents racine

| Fichier | Rôle |
|---------|------|
| `README.md` | Présentation factuelle |
| `ETAT-PROJET.md` | Santé mesurée (tests, dettes) |
| `CONTRIBUTING.md` | Setup développeur |
| `TEST_LOG.md` | Journal des runs d’audit |
| `LICENSE` | MIT |
| `VERSION` | `1.0_Final` |
| `SECURITY.md` | Signalement |

Absents de ce checkout (ne pas lier comme s’ils existaient) : `README.en.md`, `CHANGELOG.md`, `LANCER.md`, `CODE_OF_CONDUCT.md`, `THIRD_PARTY_LICENSES.md`.
