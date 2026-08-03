"""smoke_test.py — DÉPRÉCIÉ.

Le serveur web :8001 est retiré. Utiliser plutôt :
  GAIA_SIM=1 QT_QPA_PLATFORM=offscreen python scripts/bench_features.py
  GAIA_SIM=1 python -m pytest tests/ -q
"""
import sys

print(
    "smoke_test.py (:8001) désactivé.\n"
    "  → scripts/bench_features.py  ou  pytest tests/\n"
    "  → Escape: GAIA_ALLOW_WEB=1 + supervisor.py (non recommandé)"
)
sys.exit(2)
