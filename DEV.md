# DEV.md — Gaia-Supervisor (Ga-ia / Gaia-Opal)

Guide de mise en route pour les développeurs. Pour l'usage final, voir
`installer/README-INSTALLATION.md` et `FONCTIONNALITES-GAIA-OPAL.md`.

## 1. Prérequis

- **Python 3.11** (le build CI et le venv de dev cible `D:\Gaia\.venv` sont en 3.11.0).
- **Windows** recommandé (PyQt6 + `pywin32` + PyInstaller ciblent Windows).
- Git.

## 2. Cloner

```bash
git clone git@github.com:Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
```

## 3. Créer le venv et installer les dépendances

Deux sources de dépendances sont gardées synchronisées :

| Fichier | Usage |
|---------|-------|
| `pyproject.toml` (`[project].dependencies`) | Référence pour `pip install .` et outils modernes |
| `requirements.txt` | Utilisé par le build CI (`.github/workflows/build.yml`) et `installer\Install-Gaia.bat` |

Installer (venv local) :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -U pip
pip install -r requirements.txt
pip install cadquery        # lourd (tire OCCT) ; optionnel selon les modules 3D
```

> **Note cadquery** : `cadquery>=23,<26` est déclaré dans `pyproject.toml` (importé par
> `modules/gaia_3d.py`). Si vous n'utilisez pas la 3D, vous pouvez l'omettre — mais
> `tests/test_imports.py` le signalera comme FAIL (non bloquant pour le reste).

## 4. Démarrer l'application

Depuis la racine du repo (le `sys.path` est injecté automatiquement par les launchers) :

| Commande | Rôle |
|----------|------|
| `python gaia_opal_run.py` | **Launcher recommandé** (app native PyQt6) |
| `python os.py` | Boot complet Gaia-OS (kernel + services + serveur web + app native) |
| `python os.py web` | Boot + serveur web seulement |
| `python os.py native` | Boot + app native seulement |
| `python os.py audit` | Audit du système (pas de boot) |
| `python os.py status` | État du système |
| `python supervisor.py` | Serveur legacy FastAPI/uvicorn |

Le bootstrap (`core/bootstrap.py`) ajoute `core/`, `modules/`, `ui/`, `tools/`,
`apps/`, `kernel/` au `sys.path` — c'est lui qui résout les imports plats
(ex. `ui_cube`, `gaia_3d`).

## 5. Tests

```bash
# Validation légère des imports/keys (offscreen, ne lance pas l'UI) :
python -m tests.test_imports

# Tous les tests du dossier tests/ :
python -m pytest tests/ -q
```

`tests/test_imports.py` vérifie : bootstrap résolvable, `ui_cube` → `ui/ui_cube.py`
(bug runtime *cube* corrigé), `gaia_opal` importable, `cadquery` importable,
`build_panel('cube')` instanciable. Sortie `PASS/FAIL` par check, exit 1 si échec.

## 6. CI

- `.github/workflows/build.yml` — build PyInstaller Windows + release GitHub (tags).
- `.github/workflows/smoke.yml` — smoke-test léger (lint + `tests/test_imports`) sur
  chaque push, pour détecter les régressions d'import sans rebuild lourd.

## 7. Layout du dépôt (après le ménage post-audit)

```
Gaia-Supervisor/
├── gaia_opal_run.py      # launcher app native (recommandé)
├── gaia_opal.py          # module app
├── os.py                 # launcher Gaia-OS (boot kernel)
├── supervisor.py         # serveur legacy FastAPI
├── core/                 # bootstrap, shims sys.path
├── modules/              # logique métier (gaia_3d, face_engine, ...)
├── ui/                   # panneaux PyQt6 (ui_cube, ...)
├── apps/                 # apps enregistrées (registry.py -> build_panel)
├── kernel/               # boot kernel, services
├── tools/                # scripts one-shot
├── scripts/              # make_*, build helpers
├── tests/                # test_imports.py + tests
├── legacy/archived/      # orphelins archivés (archive_orphan/, modules_transition/)
├── pyproject.toml        # dépendances déclarées
└── requirements.txt      # miroir pour CI/installer
```

## 8. Points de vigilance (post-audit)

- **`ui_cube`** doit rester dans `ui/` (résolu via `factory_path` plat de `apps/registry.py`).
  Tout panneau UI va dans `ui/`, pas dans `tools/`.
- **Artefacts lourds** (`dist/`, `build/`, `captures/`, `data/`, `config/gaia.json`,
  `.gaia_splash_done`) sont gitignorés — ne pas les commiter.
- **`config/gaia.json`** contient un placeholder `openrouter_key: "REMPLIR_PAR_LA_CLE_OPENROUTER"`
  (pas de secret réel). Ne jamais committer de vraie clé.
- **Tag de référence** : `v1.0.1-fixes` pointe sur l'état post-audit validé (`bd45529`).
