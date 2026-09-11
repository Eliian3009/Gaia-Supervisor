# Contribuer à Gaia-Supervisor

## Prérequis

- Python 3.11 ou 3.12
- (optionnel) Rust 1.80+ pour `rust_core/`
- (optionnel) Ollama local pour le chat

## Setup développeur

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt pytest pytest-qt
```

## Lancer

```bash
# Linux / dev
python3 gaia_opal_run.py
# ou
python3 os.py native
```

Windows : `Lancer-GaiaOpal.bat` (voir `docs/ENTRYPOINTS.md`).

Le serveur web `supervisor.py` est **opt-in** : `GAIA_ALLOW_WEB=1`.

## Tests

```bash
python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 python -m pytest tests/ -q -m "not slow and not network"
```

Détail : [`docs/TESTS.md`](docs/TESTS.md).

## Règles

- Config via `GAIA_BASE` / `core.gaia_common` — pas de chemin machine en dur
- Contrat API : `{"ok": true, ...}` / `{"ok": false, "error": "..."}`
- UI en français
- Ne pas committer `config/gaia.json` ni de secrets

Licence MIT — voir `LICENSE`.
