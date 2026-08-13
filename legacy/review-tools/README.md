# Outils de relecture cloud (legacy)

Scripts **hors boucle officielle** — remplacés par :

| Actuel | Rôle |
|--------|------|
| `scripts/review_loop.py --sim` | Relecture locale + tests |
| `scripts/benchmark_loop.py` | Benchmark + relecture |
| `scripts/agent_reorg_audit.py` | Audit réorg agents |

## Contenu

| Script | Usage historique |
|--------|------------------|
| `review_full_run.py` | Relecture Nemotron Ultra (cloud) complète |
| `review_pending_run.py` | Relecture ciblée PENDING |
| `deepseek_review_batch.py` | Lot DeepSeek V4 Flash |
| `triage_review.py` | Triage fixes Nemotron |
| `apply_review.py` | Apply supervisé depuis `docs/archive/reviews/REVIEW-REPORT.md` |
| `apply_optimize.py` | Apply optimisations depuis `optimize_ping.log` |
| `optimize_ping_run.py` | Génération `optimize_ping.log` |

Rapports archivés : `docs/archive/reviews/`.
