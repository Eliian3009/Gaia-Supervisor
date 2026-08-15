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
| **Reference branch** | `main` |
| Apps | 32 panels (`apps/registry.py`) |
| Tools | **461** (`kernel/tool.py`, hash `df7f969bc2701285`) |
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

## Screenshots (updated 2026-08-15)

| Novice | Expert |
|--------|--------|
| ![simple](docs/tuto/screenshots/01-fenetre-mode-simple.png) | ![expert](docs/tuto/screenshots/04-fenetre-mode-expert.png) |

- [Module gallery](docs/validation/screenshots/index.html) (**34 PNG** — all expert panels)
- [5 UI skins](docs/validation/screenshots/5-modes/)
- [Minimal UI](docs/validation/screenshots/minimal-ui/)

Regenerate all **50 PNG**:

```bash
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_tuto_screenshots.py
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_minimal_ui.py
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_5_modes_screenshots.py
GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python3 scripts/capture_all_modules_screenshots.py
```

## Validation (2026-08-15, Linux VM)

| Suite | Result |
|-------|--------|
| Full pytest | **644 passed**, 18 failed, 4 skipped |
| Publication gate | **61 passed**, 1 skipped |
| UI skins | **5/5 PASS** |
| ToolRegistry | **461 tools** |

18 failures are integration/infra (Qdrant, OAuth live, torch/CUDA, real mesh) — not blocking UI publication. See [`DEBUG-FULL.md`](DEBUG-FULL.md) and [`AUDIT-PUBLICATION.md`](AUDIT-PUBLICATION.md).

## Documentation

- [docs/README.md](docs/README.md)
- [docs/PUBLICATION.md](docs/PUBLICATION.md) — publication checklist *(on hold)*
- [DEBUG-FULL.md](DEBUG-FULL.md) — systematic debug report
- [OUTILS-ET-PIPES.md](OUTILS-ET-PIPES.md) — tools, pipes, flow direction
- [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md)

## License

MIT — see [LICENSE](LICENSE)
