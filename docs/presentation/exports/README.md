# Exports Gaia-Opal — PDF & JPEG

Fichiers visuels prêts à consulter (sans navigateur).  
**Point d'entrée recommandé (famille) :** `Gaia-Opal-Presentation-Ergonomie.pdf`

## PDF (recommandé)

| Fichier | Pages | Contenu |
|---------|-------|---------|
| **Gaia-Opal-Presentation-Ergonomie.pdf** | **15** | **★ Comparaison ergonomique — matrice 21 modules, fiches par tier, screenshots** |
| **Gaia-Opal-Tuto-Fonctionnement.pdf** | **32** | Tutoriel illustré : mode simple, ambiances, 21 modules + screens |
| **Gaia-Opal-Presentation-Famille.pdf** | 29 | Guide maison : compagnon vivant, démo, limites réelles |
| **Gaia-Opal-Presentation-Entreprise.pdf** | 30 | Guide entreprise : Trust, ops, 21 modules |
| **Gaia-Opal-Tuto-Modes.pdf** | 14 | Cartographie 21 modules, outils par groupe |
| **Gaia-Opal-Modes-Novice-Expert.pdf** | 6 | Mode simple (chat) + mode expert (5 groupes) |
| **Gaia-Opal-Interfaces-21-modules.pdf** | 32 | Wireframes + tutoriels + Trust (code + alternatives) |
| **Gaia-Opal-Presentation-Modules.pdf** | 4 | Présentation utilisateur courte |
| **Gaia-Opal-UI-Unifiee-Synthese.pdf** | 4 | **★ Synthèse — 5 concepts interface unifiée (fusion agents)** |
| **Gaia-Opal-UI-Concept-01-chat-first.pdf** | 5 | Concept 1 — Chat d'abord |
| **Gaia-Opal-UI-Concept-02-hub-tuiles.pdf** | 5 | Concept 2 — Hubs en tuiles |
| **Gaia-Opal-UI-Concept-03-rail-contextuel.pdf** | 5 | Concept 3 — Rail contextuel |
| **Gaia-Opal-UI-Concept-04-onglets-recherche.pdf** | 5 | Concept 4 — Onglets + recherche ⌘K |
| **Gaia-Opal-UI-Concept-05-flux-unique.pdf** | 5 | Concept 5 — Flux unique (scroll) |

### Interface unifiée — voir en ligne (HTML, pas PDF GitHub)

GitHub **ne prévisualise pas** les PDF — utilisez ces liens HTML :

| Lien | Contenu |
|------|---------|
| [**★ Page d'accueil**](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/cursor/ui-unifiee-pdf-56e3/docs/presentation/alternatives-unifiees/voir.html) | Menu des 5 concepts |
| [Synthèse](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/cursor/ui-unifiee-pdf-56e3/docs/presentation/alternatives-unifiees/index.html) | Comparaison + recommandation |
| [Concept 1 — Chat](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/cursor/ui-unifiee-pdf-56e3/docs/presentation/alternatives-unifiees/concept-01-chat-first.html) | Chat d'abord |
| [Concept 2 — Tuiles](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/cursor/ui-unifiee-pdf-56e3/docs/presentation/alternatives-unifiees/concept-02-hub-tuiles.html) | Hubs en tuiles |
| [Concept 3 — Rail](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/cursor/ui-unifiee-pdf-56e3/docs/presentation/alternatives-unifiees/concept-03-rail-contextuel.html) | Rail contextuel |
| [Concept 4 — Onglets](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/cursor/ui-unifiee-pdf-56e3/docs/presentation/alternatives-unifiees/concept-04-onglets-recherche.html) | Onglets + ⌘K |
| [Concept 5 — Flux](https://htmlpreview.github.io/?https://raw.githubusercontent.com/Eliian3009/Gaia-Supervisor/cursor/ui-unifiee-pdf-56e3/docs/presentation/alternatives-unifiees/concept-05-flux-unique.html) | Flux unique |

Aligné **v3.0.0-opal** : 24 modules, Orange Rouille, Mesh/mobile, settings_hub V232.

### Contenu PDF Ergonomie (inspiration doc)

1. **Couverture** — 21 modules, 6 niveaux, 5 groupes rapides
2. **Principes** — chat d'abord, actions primaires, Trust=0, barre accès rapide
3. **Matrice** — tier · complexité · chat · clics · actions simples
4. **Fiches par tier** — 2 modules/page, screenshot, boutons, phrases chat
5. **Conclusion** — launchers et liens

## JPEG

| Fichier | Contenu |
|---------|---------|
| Gaia-Opal-Ergonomie-page-01…15.jpg | Pages du PDF ergonomie |
| Gaia-Opal-Tuto-Fonctionnement-page-*.jpg | Pages du tuto fonctionnement (si généré) |
| Gaia-Opal-Shell-3-colonnes.jpg | Schéma interface 3 colonnes |
| Gaia-Opal-Cartographie-21-modules.jpg | Carte des 21 apps |
| Gaia-Opal-Modes-page-01…06.jpg | Pages PDF modes novice/expert |
| Gaia-Opal-Interfaces-page-01…32.jpg | Pages PDF interfaces |
| Gaia-Opal-Famille-page-*.jpg · Gaia-Opal-Entreprise-page-*.jpg | Guides audience |

## Régénérer (un clic)

```bat
Creer-Presentation-Ergonomie.bat       REM ergonomie HTML → PDF
Creer-Tuto-Fonctionnement.bat          REM captures + tuto fonctionnement
scripts\Build-UI-Unifiee-Presentations.bat  REM 5 concepts UI unifiée → PDF
Creer-Bureau-Presentation.bat          REM raccourcis Bureau + copies PDF
```

### Pipeline détaillé

```bat
scripts\Capture-Tuto-Screenshots.bat
scripts\Capture-All-Modules.bat
scripts\Build-Presentation-Ergonomie.bat
scripts\Build-Tuto-Fonctionnement.bat
scripts\Build-Audience-Presentations.bat
scripts\Build-Modes-HTML.bat
scripts\Build-Interfaces-HTML.bat
scripts\Export-Presentation-PDF-JPEG.bat
```

## Données éditables

| Fichier | Contenu |
|---------|---------|
| `core/module_ergonomics.py` | Matrice ergonomie (source PDF ergonomie) |
| `core/companion_vibes.py` | Ambiances compagnon vivant |
| `docs/presentation/modules_tutorials.json` | Tutoriels, phrases NL |
| `docs/presentation/trust_by_module.json` | Trust par module |
| `docs/presentation/DESIGN.md` | Design system Gaia Crystal |

## GitHub (liens directs)

- [**Ergonomie PDF**](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Presentation-Ergonomie.pdf)
- [Tuto fonctionnement PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Tuto-Fonctionnement.pdf)
- [Guide famille PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Presentation-Famille.pdf)
- [Guide entreprise PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Presentation-Entreprise.pdf)
- [Tutoriel pas à pas PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Tuto-Modes.pdf)
- [Modes novice/expert PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Modes-Novice-Expert.pdf)
- [Interfaces PDF](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Interfaces-21-modules.pdf)
- [Cartographie JPEG](https://github.com/Eliian3009/Gaia-Supervisor/blob/main/docs/presentation/exports/Gaia-Opal-Cartographie-21-modules.jpg)
