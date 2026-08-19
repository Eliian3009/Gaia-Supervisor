# Gaia-Supervisor — instructions agents

## Cursor Agent Skills (Superpowers)

Ce dépôt inclut [obra/superpowers](https://github.com/obra/superpowers) dans `.cursor/skills/superpowers/`.

**Règle :** avant implémentation, debug ou revue, lire le `SKILL.md` pertinent (ex. `brainstorming`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`).

Index : [`.cursor/skills/README.md`](.cursor/skills/README.md)

Mise à jour des skills vendus :

```bash
./scripts/sync-superpowers-skills.sh
```

## Gaia-Opal (runtime)

- Skills métier offline : [`skills/`](skills/) (ToolRegistry, chat Ga-ia)
- Tests : `TEST_LOG.md` + `pytest` / smoke GUI
- Branches agent : `cursor/<descriptif>-055a`

## Environnement headless Linux (Cursor Cloud / CI)

L'app cible Windows mais tourne en dev/CI sur Linux offscreen. Un venv est
préparé dans `.venv` (Python 3.12) avec `requirements.txt` + extras
(`cryptography pillow reportlab pandas matplotlib trimesh huggingface_hub
pyarrow pytest`). La stack lourde `torch/cadquery/triton/datasets` n'est pas
installée par défaut (zones d'échec intégration connues, cf. `DEBUG-FULL.md`).

Toujours activer le venv et exporter ces variables avant toute commande :

```bash
source .venv/bin/activate
export QT_QPA_PLATFORM=offscreen GAIA_SIM=1 PYTHONPATH=core
```

- `PYTHONPATH=core` : requis pour les scripts autonomes (`scripts/*.py`,
  `tools/*.py`) qui font `import bootstrap` (shim `sys.path` plat).
- Smoke : `python tests/test_imports.py`
- Gate pytest : voir bloc « Tests » du `README.md`
- Serveur web : `python os.py web` → API sur `http://127.0.0.1:8001/`
- Captures UI : `python scripts/capture_tuto_screenshots.py`
