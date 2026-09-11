# Contribuer à Gaia-Supervisor

## Prérequis

- Python **3.11 ou 3.12** (Windows et Linux / Omarchy)
- (optionnel) Rust pour `rust_core/` / `rust/`
- (optionnel) Ollama local pour le chat (`http://127.0.0.1:11434`)

## Setup développeur

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt pytest pytest-qt pytest-timeout
```

## Lancer

**Linux / Omarchy :**

```bash
python3 gaia_opal_run.py
# ou
python3 os.py native
# ou
./scripts/launch-gaia-opal.sh
```

**Windows :** `Lancer-GaiaOpal.bat` (chaîne `scripts/launchers/_boot.bat` → `gaia_opal_run.py`). Voir [`docs/ENTRYPOINTS.md`](docs/ENTRYPOINTS.md).

Le serveur web `supervisor.py` est **opt-in** : `GAIA_ALLOW_WEB=1`.

## Tests

```bash
python -m tests.test_imports
QT_QPA_PLATFORM=offscreen GAIA_SIM=1 GAIA_TEST_MODE=1 \
  python -m pytest tests/ -q -m "not slow and not network"
```

Dernier chiffrage : [`TEST_LOG.md`](TEST_LOG.md) · détail [`docs/TESTS.md`](docs/TESTS.md).

## Règles

- Config via `GAIA_BASE` / `core.gaia_common` — pas de chemin machine en dur
- Contrat API : `{"ok": true, ...}` / `{"ok": false, "error": "..."}`
- UI en français
- Ne pas committer `config/gaia.json` ni de secrets
- Documenter Windows **et** Linux quand un chemin ou un port change

Licence MIT — voir [`LICENSE`](LICENSE).
