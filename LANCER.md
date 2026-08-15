# Lanceurs Gaia-Opal — index

**v1.0_Final** · **boot unique** : `gaia_opal_run.py` → `os.py native` → `gaia_opal.py`

---

## Quotidien (racine)

| Fichier | Usage |
|---------|--------|
| **`Lancer-GaiaOpal-Avec-Ollama.bat`** | **Recommandé** — Ollama + boot unique |
| `Lancer-GaiaOpal-Mode-Simple.bat` | Mode novice — chat Ga-ia |
| `Lancer-GaiaOpal-Mode-Expert.bat` | Mode expert — 32 modules + 5 skins |
| `Lancer-GaiaOpal.bat` | Même boot (raccourci bureau) |
| `Lancer-GaiaOpal-Diag.bat` | Diagnostic — console + logs |

Tous passent par `scripts/launchers/_boot.bat` (crash_guard, venv, logs).

---

## Validation / tests (racine)

| Fichier | Usage |
|---------|--------|
| **`Lancer-Gate-Publication.bat`** | Gate publication |
| `Lancer-Tests-GUI.bat` | Smoke tests GUI |
| `Lancer-Benchmark.bat` | Menu benchmark |
| `Lancer-Verify-Real-PC.bat` | Backends réels (pas SIM) |

---

## Setup Bureau / PDF (`scripts/launchers/setup/`)

| Script | Rôle |
|--------|------|
| `creer-bureau-gaia.bat` | Raccourci Bureau Gaia-Opal |
| `creer-bureau-presentation.bat` | Raccourcis présentation |
| `creer-presentation-ergonomie.bat` | PDF ergonomie |
| `creer-tuto-fonctionnement.bat` | PDF tuto |
| `creer-formation-pdf.bat` | PDF formation |

Racine : `Creer-*.bat` → redirections vers `setup/`.

---

## Développement (`scripts/launchers/dev/`)

Voir section précédente — gate, benchmark, phase-loop, review, etc.

---

## Documentation (`scripts/launchers/docs/`)

Présentations HTML, tuto modes.

---

## Obsolètes

| Fichier | Remplacement |
|---------|--------------|
| `start_gaia.bat` | `Lancer-GaiaOpal-Avec-Ollama.bat` |
| `install_gaia_opal.cmd` | `Install-Gaia.bat` |
| `Lancer-GaiaOpal-Log.bat` | `Lancer-GaiaOpal-Diag.bat` |
| `gaia_opal_panels.py` | `apps/registry.py` |

---

## Helpers

| Fichier | Rôle |
|---------|------|
| `scripts/launchers/_boot.bat` | Boot unique Windows |
| `scripts/launchers/_common.bat` | Résolution `GAIA_BASE` + `%PY%` |
| `scripts/launch-gaia-opal.sh` | Boot Linux |

Détail : [`docs/ENTRYPOINTS.md`](docs/ENTRYPOINTS.md)
