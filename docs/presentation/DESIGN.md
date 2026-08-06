# DESIGN.md — Gaia-Opal présentation HTML/PDF

*Design system pour docs/presentation/ · aligné Impeccable + thème PyQt6 « Gaia Crystal »*

## Mode

**Operate** — documents de formation et référence produit. Lisibles, imprimables, sans fioritures.

## Palette

| Token | Valeur | Usage |
|-------|--------|--------|
| `--bg-app` | `#0a0e12` | Fond pages PDF + wireframes |
| `--panel` | `#141a20` | Panneaux, cartes secondaires |
| `--panel2` | `#1c2430` | Cartes surélevées, inputs |
| `--line` | `#2a3548` | Bordures |
| `--accent` | `#5eead4` | Titres, Ga-ia, highlights |
| `--accent-ink` | `#0d9488` | Boutons, badges numérotés |
| `--ink` | `#e0e4e8` | Texte principal PDF sombre |
| `--muted` | `#8896a8` | Corps secondaire |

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
| Couverture PDF | Fond `#0a0e12` + dégradé teal radial |
| Pages contenu | Thème sombre Gaia Crystal (pas de fond blanc) |
| Phrases NL | Bordure gauche accent, fond blanc |
| Wireframes | Fond `#0a0e12` = même que `ui/novice_home.py` |
| Tables | En-tête `--panel`, pas de zebra agressif |

## Fichiers

| Fichier | Rôle |
|---------|------|
| `scripts/presentation_theme.py` | Tokens + CSS partagé (`css_ergonomie_slides`) |
| `scripts/build_ergonomie_presentation.py` | **PDF ergonomie 15 p.** |
| `scripts/export_ergonomie_pdf.py` | Export PDF ergonomie |
| `scripts/build_tuto_fonctionnement.py` | Tutoriel fonctionnement MD + HTML |
| `scripts/build_interfaces_html.py` | PDF 32 p. modules |
| `scripts/build_modes_html.py` | PDF modes |
| `scripts/build_audience_presentation.py` | PDF famille + entreprise |
| `docs/presentation/presentation-ergonomie.html` | Comparaison ergonomique |
| `docs/presentation/index.html` | Présentation navigateur |

## Régénérer

```bat
Creer-Presentation-Ergonomie.bat
Creer-Tuto-Fonctionnement.bat
scripts\Build-Interfaces-HTML.bat
scripts\Build-Modes-HTML.bat
scripts\Build-Audience-Presentations.bat
scripts\Export-Presentation-PDF-JPEG.bat
```
