"""test_boot_chain.py — Volume 10 : chaîne de boot complète du noyau.

Couvre la suite de tests boot du roadmap V10 :
    config → bus → registry → dispatcher → shutdown propre.

Sans réseau, sans serveur actif. Réutilise kernel.selftest.run_boot_checks()
(également exposée par smoke_test.py --boot).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_boot_chain_complete():
    """Toute la chaîne de boot passe (kernel RUNNING + shutdown < 5 s)."""
    from kernel.selftest import run_boot_checks
    ok, n, details = run_boot_checks(verbose=False)
    assert ok, f"chaîne de boot noyau échouée ({n} checks) : " \
               f"{[d for d in details if not d['ok']]}"


def test_boot_chain_check_count():
    """Le rapport expose un nombre de checks déterministe (8)."""
    from kernel.selftest import run_boot_checks
    ok, n, details = run_boot_checks(verbose=False)
    assert n == 8, f"n={n} (attendu 8)"
    assert len(details) == n
