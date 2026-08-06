# Validation modules — captures d'écran

Galerie générée par `scripts/capture_all_modules_screenshots.py`.  
Utilisée dans les PDF **Ergonomie** et **Tuto fonctionnement**.

## Fichiers

| Fichier | Module |
|---------|--------|
| `cube.png` | Mode simple (NoviceHome) |
| `cube-voice-image.png` | Ambiance Voix & images |
| `chat.png` … `home.png` | 20 modules mode expert (vue simplifiée) |
| `00-expert-chat.png` | Vue expert — Chat |
| `index.html` | Galerie navigateur |

Captures mode simple : `docs/tuto/screenshots/` (01-fenetre-mode-simple.png, etc.)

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
