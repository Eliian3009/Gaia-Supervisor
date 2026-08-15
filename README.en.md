# Gaia-OS / Gaia-Opal

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-pre--release-orange.svg)](#repository-status)

**Gaia-OS** is a local AI kernel. **Gaia-Opal** is the native PyQt6 desktop companion — offline-first, Trust=0, French UI.

> French is the primary language. Full README: [README.md](README.md)

## Repository status

**Not public yet.** Do not publish the repository or create a GitHub Release until Windows field validation is complete.

| Item | Value |
|------|-------|
| **Version** | `1.0_Final` (`VERSION` · `VERSION_MANIFEST.json`) |
| Apps | 32 panels (`apps/registry.py`) |
| UI modes | Novice (chat) + Expert (full module bar) |
| Visible agents | 5 chips + auto-routing to 7 backend domains |
| Default LLM | `qwen3:14b` (Ollama) |
| Platform | Windows 10/11 (primary); Linux dev with `GAIA_SIM=1` |

## Quick start (development)

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
pip install -r requirements.txt
cp config/gaia.json.example config/gaia.json
ollama pull qwen3:14b
python gaia_opal.py
```

Windows: run `Install-Gaia.bat`, then `Lancer-GaiaOpal-Avec-Ollama.bat`.

## Screenshots (updated 2026-08-14)

| Novice | Expert |
|--------|--------|
| ![simple](docs/tuto/screenshots/01-fenetre-mode-simple.png) | ![expert](docs/tuto/screenshots/04-fenetre-mode-expert.png) |

- [Module gallery](docs/validation/screenshots/index.html) (34 PNG)
- [5 UI skins](docs/validation/screenshots/5-modes/)

Regenerate: `GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python scripts/capture_tuto_screenshots.py`

## Validation (2026-08-14, Linux VM)

| Suite | Result |
|-------|--------|
| GUI smoke | 7 passed, 1 skipped |
| Model config | 4 passed |
| UI skins | 26 passed |

Full pytest has known failures outside SIM mode (Qdrant, real mesh, OAuth hardware).

## Documentation

- [docs/README.md](docs/README.md)
- [docs/PUBLICATION.md](docs/PUBLICATION.md) — publication checklist *(on hold)*
- [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md)

## License

MIT — see [LICENSE](LICENSE)
