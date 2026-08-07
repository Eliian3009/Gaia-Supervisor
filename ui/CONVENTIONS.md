# ui/ — Conventions Gaia-Opal

## Entry point

- **Actif :** `gaia_opal.py` → `GaiaOpalWindow`
- **Modules apps :** `apps/<id>/panel.py` héritant de `apps.base.BaseAppPanel`

## Shell expert (3 colonnes)

| Fichier | Rôle |
|---------|------|
| `ui/expert_sidebar.py` | Sidebar gauche (284 px) — accès rapide, filtre, groupes, thème, mode |
| `ui/center_stage.py` | Colonne centrale — fil d'Ariane, titre module, `QStackedWidget` |
| `ui/status_column.py` | Colonne droite — CPU, cluster, réseau, état live |
| `ui/novice_home.py` | Mode simple — chat Ga-ia |

## Thèmes & surfaces

- **Thèmes :** `ui/themes.py` — source unique (`THEME_DEFAULT = "Orange Rouille"`, 8 palettes)
- **Cartes / verre :** `ui/card_styles.py` — `glass_layer()`, `canvas_background_qss()`, `center_stage_qss()`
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
