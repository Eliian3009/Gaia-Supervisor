---
name: quality_audit
description: Audit complet du projet : code quality, tests, structure, documentation, score global
category: developpement
---

# Audit Qualite

Audit complet du projet : code quality, tests, structure, documentation, score global

## Audit Qualite
1. **Code Quality** : lance Kill Coding + Code Review sur tous les fichiers source
2. **Tests** : verifie le taux de reussite, l'existence de tests par source, la couverture
3. **Structure** : verifie que toutes les routes sont importables, les outils enregistres, pas d'imports morts
4. **Dependances** : verifie que tous les imports internes resolvent
5. **Documentation** : verifie la presence de docstrings, README, CHANGELOG, licence
6. **Score composite** : moyenne ponderee de tous les sous-scores (code 40%, tests 30%, structure 15%, docs 15%)
