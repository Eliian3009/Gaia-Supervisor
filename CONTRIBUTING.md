# Contributing to Gaia-Supervisor

Thank you for your interest in Gaia-OS / Gaia-Opal. This document explains how to contribute effectively.

## Language

- **UI and user-facing strings:** French (product choice).
- **Code, comments, commit messages:** French or English — stay consistent within a file.
- **Documentation:** French primary; English summary in [README.en.md](README.en.md).

## Getting started

### Prerequisites

- **Python 3.11** (3.12 not validated everywhere)
- **Windows 10/11** for full desktop UI (PyQt6)
- **Ollama** for local LLM inference ([ollama.com](https://ollama.com))

### Setup

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
# Windows (recommended)
Install-Gaia.bat
# Or manual
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy config\gaia.json.example config\gaia.json
```

Set `GAIA_BASE` to your data directory (default `%USERPROFILE%\Gaia` on Windows).

### Run

```bat
Lancer-GaiaOpal-Avec-Ollama.bat
```

Simulation mode (no hardware): `set GAIA_SIM=1`

## Development workflow

1. Fork the repository and create a branch: `cursor/<topic>-055a` or `feature/<topic>`.
2. Make focused changes — one concern per PR.
3. Run targeted tests before pushing:

```bash
pytest tests/test_models_coherence.py tests/gui/test_smoke_ui.py -q
```

4. Open a pull request against `main` with a clear description and screenshots for UI changes.

## Coding conventions

- **Config:** single source via `core/gaia_common.py` (`cfg()`, `DEFAULTS`). No hardcoded `D:\Gaia` or user paths.
- **API contract:** `{"ok": bool, ...}` via `ok()` / `err()` helpers.
- **Trust=0:** destructive or network actions require explicit confirmation.
- See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [CONVENTIONS.md](CONVENTIONS.md) if present.

## What not to commit

- `config/gaia.json`, `.env`, secrets, API keys
- Personal paths (`C:\Users\...`), face images, logs, `memory/`, `state/`
- Large binaries (models, EXE) — use GitHub Releases

## Internal / dev-only files

The following are development artifacts and may be gitignored over time:

- `TEST_LOG.md`, `RAPPORT-*.md`, `security-audit-report.md`

## Questions

Open a [GitHub Discussion](https://github.com/Eliian3009/Gaia-Supervisor/discussions) or an issue labeled `question`.
