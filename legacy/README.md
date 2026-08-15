# Legacy Gaia-Supervisor / Gaia-Opal

**v1.2 :** stubs racine supprimés — code complet dans `legacy/archived/*_full.py` uniquement.

## Entry point actif

| Fichier | Description |
|---------|-------------|
| **`gaia_opal.py`** | UI PyQt6 — 32 apps |
| **`gaia_opal_run.py`** | Boot Windows/Linux (crash_guard → os.py native) |
| **`Lancer-GaiaOpal-Avec-Ollama.bat`** | Lanceur recommandé |

## Archivé (`legacy/archived/`)

| Fichier | Remplacement |
|---------|--------------|
| `gaia_app_full.py` | `gaia_opal.py` |
| `gaia_opal_panels_full.py` | `apps/registry.py` |
| `main_window_full.py` | `gaia_opal.py` + `apps/registry.py` |
| `start_gaia.bat` | `Lancer-GaiaOpal-Avec-Ollama.bat` |
| `install_gaia_opal.cmd` | `Install-Gaia.bat` |

Les stubs racine `gaia_opal_panels.py` ont été **retirés** (v1.0_Final).

## Optionnel

| Fichier | Usage |
|---------|--------|
| `supervisor.py` | Web `:8001` si `GAIA_ALLOW_WEB=1` |
