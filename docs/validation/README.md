# Validation modules — captures d'écran

Galerie générée par `scripts/capture_all_modules_screenshots.py`.  
Utilisée dans les PDF **Ergonomie** et **Tuto fonctionnement**.

**Thème des captures :** Orange Rouille (Wasteland v4 · pile de surfaces homogène — commit `0dc34cd`).

## Fichiers

| Fichier | Module |
|---------|--------|
| `cube.png` | Mode simple (NoviceHome) |
| `cube-voice-image.png` | Ambiance Voix & images |
| `chat.png` … `home.png` | 20 modules mode expert (vue simplifiée) |
| `00-expert-chat.png` | Vue expert — Chat |
| `index.html` | Galerie navigateur |

Captures mode simple / expert : [`docs/tuto/screenshots/`](../tuto/screenshots/) · galerie [`wasteland-premium.html`](../tuto/wasteland-premium.html)

## Régénérer

```bat
scripts\Capture-All-Modules.bat
scripts\Capture-Tuto-Screenshots.bat
```

Pipeline complet :

```bat
Creer-Presentation-Ergonomie.bat
Creer-Tuto-Fonctionnement.bat
Lancer-Phase-Correction.bat
```

## PDF utilisant ces captures

| PDF | Screenshots |
|-----|-------------|
| `Gaia-Opal-Presentation-Ergonomie.pdf` | validation + tuto |
| `Gaia-Opal-Tuto-Fonctionnement.pdf` | tuto + validation |
| `Gaia-Opal-Presentation-Famille.pdf` | tuto mode simple |

## Rapport phases

`PHASE-CORRECTION-latest.md` à la racine du projet.
