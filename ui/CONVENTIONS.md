# ui/ — Conventions Gaia-Opal

## Entry point

- **Actif :** `gaia_opal.py` → `GaiaOpalWindow` (**Ga-iA-Opal-V0.1**, sidebar Accueil/Chat/Réseau/…)
- **Modules apps :** `apps/<id>/panel.py` héritant de `apps.base.BaseAppPanel` (registre toujours là ; plus monté dans le shell principal)

## Shell expert (3 colonnes)

| Fichier | Rôle |
|---------|------|
| `ui/expert_sidebar.py` | Sidebar gauche (284 px) — accès rapide, filtre, groupes, thème, mode |
| `ui/center_stage.py` | Colonne centrale — fil d'Ariane, titre module, `QStackedWidget` |
| `ui/status_column.py` | Colonne droite — CPU, cluster, réseau, état live |
| `ui/novice_home.py` | Mode simple — chat Ga-ia |

## Thèmes & surfaces

- **Palettes :** `ui/themes.py` — source historique (`THEME_DEFAULT = "Orange Rouille"`, 8 palettes, bascule à chaud)
- **Tokens unifiés :** `ui/theme.py` — `THEME` (source canonique des valeurs) + `build_qss()` + `apply_theme()`
- **Cartes / verre :** `ui/card_styles.py` — `glass_layer()`, `canvas_background_qss()`, `center_stage_qss()` (dérive ses constantes depuis `THEME`, aucun hex en dur)
- **Texture :** `ui/widgets/wasteland_textures.py` — génère `surface_master.png` (cache)

### Tokens `THEME` (ui/theme.py) — source unique des couleurs

**Règle :** AUCUN hex en dur hors `ui/theme.py` et `ui/themes.py`. Tout widget passe par
`THEME` (ou `ui.themes.get_t()` pour les valeurs de thème courant). Valeurs par défaut
= thème actif **Orange Rouille** (Wasteland).

| Token | Valeur défaut | Usage |
|-------|---------------|-------|
| `bg` | `#0e0805` | fond racine (`#gaia_canvas`, fenêtre) |
| `bg_alt` | `#181008` | panneaux secondaires, champs (panel) |
| `surface` | `#261610` | cartes, modules, boutons (panel2) |
| `border` | `#6b4428` | bordures, séparateurs (line) |
| `accent` | `#f09040` | accent principal : focus, rails, titres |
| `accent_hover` | `#ffc070` | hover, checked, titres forts (accent2) |
| `accent_dim` | `#a07858` | accent assombri : dégradés, rails (dim) |
| `fg` | `#faf0e4` | texte principal (ink) |
| `fg_muted` | `#d4a882` | texte secondaire (muted) |
| `fg_dim` | `#a07858` | texte discret (dim) |
| `on_accent` | `#1a0c06` | texte sur fond accent (contraste WCAG) |
| `success` | `#d4b85a` | ok / succès (green) |
| `warning` | `#f0b848` | avertissement (gold) |
| `danger` | `#e85a30` | erreur / danger (red) |
| `selection` | `#3d2414` | sélection, hover boutons (sel) |
| `hover_rgba` / `hover_soft` | calculés | surbrillances accent (0.35 / 0.08) |
| `radius` / `radius_lg` | `10px` / `12px` | coins cartes, champs / en-têtes module |
| `font_family` / `font_mono` | `'Segoe UI'` / `'Consolas'` | typographie UI / mono |
| `font_size` / `font_size_sm` | `12px` / `10px` | tailles de base |

**API `ui.theme` :** `THEME` (dict), `sync()` (rafraîchit depuis le thème actif),
`build_qss()` (QSS global généré depuis les tokens), `apply_theme(app, name=None)`
(point d'entrée unifié → `ui.themes.apply_theme_opal` + `sync()`), `set_theme()`, `get_t()`.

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
- Hex en dur dans un widget / panel (→ passer par `THEME` ou `get_t()`)
