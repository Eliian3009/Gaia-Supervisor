# ui/ — Conventions Gaia-Opal

## Entry point

- **Actif :** `gaia_opal.py` → `GaiaOpalWindow`
- **Modules apps :** `apps/<id>/panel.py` héritant de `apps.base.BaseAppPanel`

## Thèmes & surfaces

- **Thèmes :** `ui/themes.py` — source unique (`THEME_DEFAULT = "Orange Rouille"`)
- **Cartes / verre :** `ui/card_styles.py` — `glass_layer()`, `canvas_background_qss()`
- **Texture :** `ui/widgets/wasteland_textures.py` — génère `surface_master.png` (cache)

## Imports autorisés dans un panel app

```python
from apps.base import BaseAppPanel
from ui.themes import get_t
from ui.card_styles import CARD_QSS
```

## Ne pas réintroduire

- `ui/sidebar.py`, `ui/activity_bar.py`, `ui/preview.py`, `ui/panels/*`
- Textures dupliquées par widget (`background-image` sur cartes)
- `from ui.main_window import GaiaOpalWindow`
