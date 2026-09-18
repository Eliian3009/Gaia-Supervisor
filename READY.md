# READY — Smoke Ga-iA Opal (Sprint 1)

Checklist des **7 tuiles Accueil Gravure**. A cocher sur PC-Puissance apres `Lancer-GaiaOpal.bat` ou `python gaia_opal.py`.

## Prerequis
- [ ] Ollama demarre (`http://127.0.0.1:11434`)
- [ ] Au moins un modele local (ex. Qwen)
- [ ] Icones `assets/icons/gravure/*.png` presentes
- [ ] Pre-vol au demarrage : message barre d'etat sans erreur bloquante

## 7 tuiles
| # | Tuile | Attendu | Stub OK ? |
|---|-------|---------|-----------|
| 1 | Accueil | Tuiles cuivre + metriques | Non |
| 2 | Chat | Message -> reponse Ollama | Non |
| 3 | Projet | Creer / lister / selectionner un projet | Non |
| 4 | Connaissance | Shell + DeepTutor si dispo | Oui si DeepTutor absent |
| 5 | Creation | Photo OK ; video/schema/3D stubs possibles | Oui hors photo |
| 6 | Appareil | Camera / Visages / Micro sans crash import | Oui sans camera |
| 7 | Reseau | Scans ; Danger bride Trust=0 | Non (scans) |
| - | Configuration | Sante, logs, Trust journal, Providers | Non |

## Trust=0
- [ ] Configuration -> onglet **Trust** : journal visible
- [ ] Danger : pas d'action offensive reelle

## GO / NO-GO
**GO** si Chat + Projet + Accueil + Config Trust OK et aucun crash au boot.
