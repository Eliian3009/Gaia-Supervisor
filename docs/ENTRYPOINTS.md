# Entrypoints Gaia-OS / Gaia-Opal — v1.0_Final

## Boot unique (tous les lanceurs Windows)

```text
Lancer-GaiaOpal*.bat
  → scripts/launchers/_boot.bat
  → gaia_opal_run.py     (crash_guard, venv, logs, HiDPI)
  → os.py native         (kernel.boot_os — UI seule, pas de web :8001)
  → gaia_opal.py         (GaiaOpalWindow PyQt6)
```

| Lanceur | Effet |
|---------|--------|
| `Lancer-GaiaOpal-Avec-Ollama.bat` | Ollama warm + boot unique |
| `Lancer-GaiaOpal.bat` | Boot unique (défaut) |
| `Lancer-GaiaOpal-Mode-Simple.bat` | `GAIA_FORCE_UI_MODE=novice` |
| `Lancer-GaiaOpal-Mode-Expert.bat` | `GAIA_FORCE_UI_MODE=expert` |
| `Lancer-GaiaOpal-Diag.bat` | Console visible + logs |

Index complet : [`LANCER.md`](../LANCER.md)

## Linux / dev

```bash
./scripts/launch-gaia-opal.sh
# ou
python3 gaia_opal_run.py
# ou (sans os.py)
python3 gaia_opal.py
```

## PyInstaller EXE

Entry point : **`gaia_opal.py`** (`build_opal.spec`) — boot kernel interne.

## Commandes `os.py` (ops)

| Commande | Effet |
|----------|--------|
| `native` | Boot kernel + UI PyQt6 uniquement |
| `web` | Boot kernel + uvicorn :8001 (nécessite `GAIA_ALLOW_WEB=1`) |
| `start` | Boot kernel + web + native |
| `audit` | Gaialyzer (sans boot) |
| `status` | État kernel |
| `stop` | Arrêt |

## Règles d'import

1. `import bootstrap` en **premier** dans `gaia_opal.py`
2. **Ne pas** mettre `kernel/` dans `PYTHONPATH` permanent
3. Config : `core.gaia_common` — pas de chemins absolus en dur

## Obsolètes

| Fichier | Remplacement |
|---------|--------------|
| `start_gaia.bat` | `Lancer-GaiaOpal-Avec-Ollama.bat` |
| `install_gaia_opal.cmd` | `Install-Gaia.bat` |
| `Lancer-GaiaOpal-Log.bat` | `Lancer-GaiaOpal-Diag.bat` |
| `supervisor.py` sans flag | `Lancer-GaiaOpal.bat` |

Voir [`LEGACY.md`](LEGACY.md).
