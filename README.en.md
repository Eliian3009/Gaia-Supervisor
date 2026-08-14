# Gaia-OS / Gaia-Opal

[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](requirements.txt)
[![Version](https://img.shields.io/badge/version-10.0.0--opal--gaiafinal-orange.svg)](VERSION)

**Gaia-OS** is a local AI kernel (services, ToolRegistry, mesh). **Gaia-Opal** is the native desktop companion — **offline-first**, **Trust=0**, French UI, PyQt6.

> French is the primary language for the product UI and main documentation.  
> See [README.md](README.md) for the full French README.

## Quick start

```bash
git clone https://github.com/Eliian3009/Gaia-Supervisor.git
cd Gaia-Supervisor
```

**Windows (recommended):** run `Install-Gaia.bat`, then `Lancer-GaiaOpal-Avec-Ollama.bat`.

**Manual:**

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy config\gaia.json.example config\gaia.json
ollama pull qwen3:14b
python gaia_opal.py
```

## Features

| Principle | Description |
|-----------|-------------|
| Offline-first | Models and data under `GAIA_BASE` — no cloud required |
| Trust=0 | No network/mail/deploy without explicit confirmation |
| Two UI modes | **Simple** (chat + agents) · **Expert** (32 grouped modules) |
| Local LLM | Ollama — default chat model `qwen3:14b` |

## Documentation

| Document | Content |
|----------|---------|
| [docs/README.md](docs/README.md) | Documentation index (French) |
| [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md) | Installation |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to contribute |
| [SECURITY.md](SECURITY.md) | Security policy |

## Repository layout

```
Gaia-Supervisor/
├── gaia_opal.py          # Desktop entry point
├── core/                 # Config, Ollama client, shared libs
├── kernel/               # Gaia agent kernel
├── modules/              # Feature modules (mesh, voice, security…)
├── ui/                   # PyQt6 interface
├── config/               # gaia.json.example (copy to gaia.json)
├── installer/            # Windows installer scripts
├── docs/                 # Guides, tutorials, PDF exports
└── tests/                # pytest suite
```

## License

MIT — see [LICENSE](LICENSE). Third-party attributions: [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

## Links

- **Repository:** https://github.com/Eliian3009/Gaia-Supervisor
- **Releases:** https://github.com/Eliian3009/Gaia-Supervisor/releases
