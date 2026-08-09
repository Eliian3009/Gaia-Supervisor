# Legacy Gaia-Supervisor / Gaia-Opal

**v1.2 :** stubs racine supprimés — code complet dans `legacy/archived/*_full.py` uniquement.

## Entry point actif

| Fichier | Description |
|---------|-------------|
| **`gaia_opal.py`** | UI native 3 colonnes, 21 apps |
| **`Lancer-GaiaOpal.bat`** | Lancement recommandé Windows |

## Archivé (`legacy/archived/`)

| Fichier | Remplacement |
|---------|--------------|
| `gaia_app_full.py` | `gaia_opal.py` |
| `gaia_opal_panels_full.py` | `apps/*/panel.py` |
| `main_window_full.py` | `gaia_opal.py` + `apps/registry.py` |

Les stubs racine (`gaia_app.py`, `gaia_opal_panels.py`, `ui/main_window.py`) ont été **retirés en v1.2**.

## Optionnel

| Fichier | Usage |
|---------|--------|
| `supervisor.py` | Web `:8001` si `GAIA_ALLOW_WEB=1` |
