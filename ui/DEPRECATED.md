# UI legacy — dépréciation v1.0.0-opal

## Entry point actif

| Fichier | Rôle |
|---------|------|
| **`gaia_opal.py`** | Fenêtre principale `GaiaOpalWindow` — sidebar 21 apps, zone centrale, colonne état |
| **`apps/registry.py`** | Catalogue `AppSpec` + `build_panel()` |
| **`ui/status_column.py`** | Colonne droite permanente (CPU, réseau, périphériques) |

Lancement : `python gaia_opal.py` ou `Gaia-Opal.exe` (PyInstaller `build_opal.spec`).

## Modules dépréciés (conservés pour référence)

| Fichier | Remplacement | Suppression |
|---------|--------------|-------------|
| **`ui/main_window.py`** | `gaia_opal.py` + `apps/registry.py` | v1.1 |
| **`ui/preview.py`** | `ui/status_column.py` | v1.1 (si plus importé) |

`ui/main_window.py` expose encore 6 panneaux via `ui/panels/*` (dashboard, camera, files, creator3d, image_gen, placeholder). Ces panneaux restent utilisables en isolation mais ne sont **plus** montés par le shell Opal.

## Ce qui reste partagé

- **`ui/themes.py`** — palettes (importées par `gaia_opal.py`)
- **`ui/panels/*`** — widgets réutilisables (certains migrés depuis `gaia_opal_panels.py`)
- **`ui/widgets/*`** — CRT, barres, etc.

## Migration développeur

```python
# Avant (legacy)
from ui.main_window import GaiaOpalWindow

# Après (v1.0+)
from gaia_opal import GaiaOpalWindow  # ou python gaia_opal.py
from apps.registry import build_panel, list_apps
```

Ne pas réintroduire d'import de `ui.main_window` dans `gaia_opal.py`.
