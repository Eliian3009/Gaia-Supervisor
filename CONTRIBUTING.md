# Guide de contribution — Gaia-Opal

Merci de contribuer à Gaia-Opal. Ce dépôt est **offline-first** et régi par **Trust=0** : toute contribution doit respecter ces principes.

## Avant de commencer

Lisez les documents de référence :

- [`CONVENTIONS.md`](CONVENTIONS.md) — architecture, `gaia_common`, entry points, nomenclature
- [`docs/TRUST-AND-SECURITY.md`](docs/TRUST-AND-SECURITY.md) — Trust=0, jetons de confirmation, garde-fous

## Nommage des branches

| Type | Format | Exemple |
|------|--------|---------|
| Fonctionnalité | `cursor/<sujet-court>-<id>` | `cursor/live-creations-v3-a1b2` |
| Correctif | `cursor/fix-<sujet>-<id>` | `cursor/fix-gaia-base-paths-c3d4` |
| Intégration | `Ga-ia-pro-merged` | branche d’assemblage avant `main` |

- Préfixe `cursor/` obligatoire pour le travail agent ou collaboratif
- Sujet en minuscules, tirets, sans espaces
- Ne pas coder de chemins absolus (`D:\Gaia`) — utiliser `GAIA_BASE` via `gaia_common`

## Processus de pull request

1. **Fork / branche** depuis `main` ou `Ga-ia-pro-merged` selon le périmètre
2. **Développer** en respectant `CONVENTIONS.md` (contrat `ok()` / `err()`, UI française)
3. **Tester** localement (voir ci-dessous) — exit 0 obligatoire
4. **Ouvrir une PR** vers `Ga-ia-pro-merged` ou `main` avec :
   - résumé en français
   - volumes Vxx concernés (si applicable)
   - preuve d’exécution (`TEST_LOG.md` ou sortie pytest)
5. **Revue** : au moins une validation avant merge ; pas de force-push sur branches partagées

## Règles Trust=0

Toute action **sortante** ou **irréversible** exige confirmation UI et jeton HMAC (`core/confirm_tokens.py`) :

- envoi de courriel, connexion réseau forcée, appairage Bluetooth, déploiement distant
- exception unique : boucle Autopilot (`modules/agent_loop.py`) avec kill-switch `GAIA_AUTOPILOT=0`

Ne jamais contourner Trust=0 dans le chat ou le terminal manuel. Détails : [`docs/TRUST-AND-SECURITY.md`](docs/TRUST-AND-SECURITY.md).

## Offline-first

- Aucune dépendance cloud obligatoire ; modèles et données sous `GAIA_BASE`
- Pas de secret, clé API ni identifiant en clair dans le code
- Imports optionnels (torch, markitdown, Qdrant) : dégradation gracieuse si absent

## Exécuter les tests

```bat
set GAIA_BASE=%CD%
set GAIA_SIM=1
pytest tests/
```

```bat
Lancer-Phase-Correction.bat
```

Vérifications complémentaires :

```bat
python scripts\review_loop.py
Lancer-Tests-GUI.bat
python os.py audit
```

Journal attendu : `TEST_LOG.md` · rapport : `REVIEW-BOUCLE-latest.md` / `PHASE-CORRECTION-latest.md`.

## Questions

Ouvrez une issue en décrivant le volume Vxx visé et le contexte matériel (Puissance / Mini-PC / SIM).
