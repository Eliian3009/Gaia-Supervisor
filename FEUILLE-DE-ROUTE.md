# Feuille de route — Gaia-OS / Gaia-Opal

*MAJ 2026-08-04 — v1.0.0-opal livré*

## État actuel

| Élément | Statut |
|---------|--------|
| UI native 21 apps | ✅ |
| Boot kernel sans web | ✅ |
| Trust=0 + recovery réseau | ✅ |
| Courriel brouillon + SMTP | ✅ |
| MSI + EXE `Gaia-Opal.exe` | ✅ |
| Doc `docs/` alignée | ✅ |
| Boucle relecture green | ✅ |

## Prochaines étapes

| Priorité | Tâche | Version |
|----------|-------|---------|
| P1 | Tests GUI Windows (`Lancer-Tests-GUI.bat`) | v1.0.1 |
| P1 | Boucle benchmark (`Lancer-Benchmark.bat`) | continu |
| P1 | Validation Mini-PC RJ45 réel | v1.0.1 |
| P2 | OAuth Microsoft Graph | v1.1 |
| P2 | Suppression legacy (`gaia_app`, `main_window`) | v1.1 |
| P3 | Pipelines LLM (LiteLLM, DSPy, Qdrant) | post-v1.1 |

## Références

- Statut détaillé : `ETAT-PROJET.md`
- Architecture : `docs/ARCHITECTURE.md`
- Tests : `TEST_LOG.md`, `docs/tuto/TUTO-GAIA-OS-OPAL.md`
- Historique milestones M1–M20 : `ROADMAP.md` (document historique)

## Commandes utiles

```bat
Lancer-GaiaOpal.bat
Lancer-Benchmark.bat
Lancer-Tests-GUI.bat
python scripts/benchmark_loop.py
python scripts/review_loop.py
python os.py audit
```
