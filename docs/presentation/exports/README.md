# Exports Gaia-Opal — PDF & JPEG

Fichiers visuels prêts à consulter (sans navigateur).

## PDF (recommandé)

| Fichier | Contenu |
|---------|---------|
| **Gaia-Opal-Presentation-Famille.pdf** | **29 pages** — guide maison : modes, compagnon vivant, 21 modules, démo, limites réelles |
| **Gaia-Opal-Presentation-Entreprise.pdf** | **30 pages** — guide entreprise : Trust, compagnon vivant, ops, 21 modules, limites réelles |
| **Gaia-Opal-Tuto-Fonctionnement.pdf** | **32 pages** — tutoriel illustré : mode simple, ambiances, 21 modules + screens |
| **Gaia-Opal-Presentation-Ergonomie.pdf** | **~18 pages** — comparaison ergonomique : matrice 21 modules, fiches par tier + screenshots |
| **Gaia-Opal-Tuto-Modes.pdf** | **14 pages** — tutoriel complet friendly (cartographie 21 modules, outils par groupe) · v1.2 |
| **Gaia-Opal-Modes-Novice-Expert.pdf** | **6 pages** — mode simple (chat) + mode expert (5 groupes) · v1.2 |
| **Gaia-Opal-Interfaces-21-modules.pdf** | **32 pages** — présentation entreprise (couverture, sommaire, 1 fiche/module) |
| **Gaia-Opal-Presentation-Modules.pdf** | Présentation utilisateur complète (4 pages) |

Chaque module du PDF interfaces contient :
- **Tutoriel** — étapes numérotées dans l'app
- **Résultat attendu** — ce que vous devez voir
- **Chat / commandes** — phrases en langage courant
- **Trust** — résumé, **code concerné** (`fichier → fonction`) et **alternatives** (effet opposé)
- **Aperçu interface** — wireframe

## JPEG

| Fichier | Contenu |
|---------|---------|
| Gaia-Opal-Shell-3-colonnes.jpg | Schéma interface 3 colonnes |
| Gaia-Opal-Cartographie-21-modules.jpg | Carte des 21 apps |
| Gaia-Opal-Tuto-page-01…14.jpg | Pages du tutoriel pas à pas (avec screens + cartographie modules) |
| Gaia-Opal-Modes-page-01…06.jpg | Pages du PDF modes novice/expert |
| Gaia-Opal-Interfaces-page-01…32.jpg | Pages du PDF interfaces |
| Gaia-Opal-Presentation-page-01…04.jpg | Pages du PDF présentation |

## Régénérer

```bat
scripts\Capture-Tuto-Screenshots.bat
scripts\Build-Tuto-Fonctionnement.bat
scripts\Build-Presentation-Ergonomie.bat
scripts\Build-Audience-Presentations.bat
scripts\Build-Tuto-Modes-HTML.bat
scripts\Build-Modes-HTML.bat
scripts\Build-Interfaces-HTML.bat
scripts\Export-Presentation-PDF-JPEG.bat
```

Éditer le contenu :

| Fichier | Contenu |
|---------|---------|
| `docs/presentation/modules_tutorials.json` | Tutoriels, résultats attendus, phrases NL |
| `docs/presentation/DESIGN.md` | Design system Gaia Crystal (anti-slop) |
| `docs/presentation/trust_by_module.json` | Trust par module — code + alternatives |

Puis rebuild HTML → PDF.

## GitHub (liens directs)

- [Guide famille PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Presentation-Famille.pdf)
- [Guide entreprise PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Presentation-Entreprise.pdf)
- [Tutoriel pas à pas PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Tuto-Modes.pdf)
- [Modes novice/expert PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Modes-Novice-Expert.pdf)
- [Interfaces PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Interfaces-21-modules.pdf)
- [Présentation PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Presentation-Modules.pdf)
- [Cartographie JPEG](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Cartographie-21-modules.jpg)
