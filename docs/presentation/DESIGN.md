# DESIGN.md — Gaia-Opal présentation HTML/PDF

*Design system pour docs/presentation/ · aligné Impeccable + thème PyQt6 « Gaia Crystal »*

## Mode

**Operate** — documents de formation et référence produit. Lisibles, imprimables, sans fioritures.

## Palette

| Token | Valeur | Usage |
|-------|--------|--------|
| `--bg-app` | `#0a0e12` | Wireframes (UI app) |
| `--panel` | `#141a20` | Panneaux sombres |
| `--accent` | `#5eead4` | Ga-ia, titres écran |
| `--accent-ink` | `#0d9488` | Accents PDF, boutons |
| `--accent-dark` | `#115e59` | Couvertures PDF |
| `--ink` | `#0f172a` | Texte PDF |
| `--muted` | `#5b6b7c` | Corps secondaire |

## Typographie

- **Corps** : Source Sans 3 (400/500/600/700)
- **Code** : JetBrains Mono
- Pas d’italique décoratif · pas de serif « premium AI »

## Anti-références (slop interdit)

- Gradients violets / beige « AI startup »
- `backdrop-filter` / glassmorphism sur les KPI
- Coins `border-radius: 24px` partout
- Phrases en fond vert menthe plein écran
- Purple `#9b6bff` (retiré de index.html)

## Composants

| Composant | Règle |
|-----------|--------|
| Couverture PDF | Fond `--accent-dark` plat + léger dégradé latéral teal |
| Cartes | Bordure 1px `--line`, radius 12px |
| Phrases NL | Bordure gauche accent, fond blanc |
| Wireframes | Fond `#0a0e12` = même que `ui/novice_home.py` |
| Tables | En-tête `--panel`, pas de zebra agressif |

## Fichiers

| Fichier | Rôle |
|---------|------|
| `scripts/presentation_theme.py` | Tokens + CSS partagé |
| `scripts/build_interfaces_html.py` | PDF 32 p. modules |
| `scripts/build_modes_html.py` | PDF modes |
| `scripts/build_tuto_modes_html.py` | PDF tutoriel |
| `docs/presentation/index.html` | Présentation navigateur |

## Régénérer

```bat
scripts\Build-Interfaces-HTML.bat
scripts\Build-Modes-HTML.bat
scripts\Build-Tuto-Modes-HTML.bat
scripts\Export-Presentation-PDF-JPEG.bat
```
