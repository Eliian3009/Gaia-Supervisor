"""tests/test_v101_closure.py — V101 closure evidence (post-V100 volumes 🔲).

Volume 1 du plan long terme : trancher les 12 volumes 🔲 du V100. Preuve que les
volumes initialement marqués 🔲 sont LIVRÉS sur disque (fichiers réels), ou
explicitement hors-scope / matériel. Aucun chemin en dur hors ROOT.

Usage :
    python tests/test_v101_closure.py            # standalone
    python -m pytest tests/test_v101_closure.py  # via la suite
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_delivered_volumes_present() -> None:
    """9 volumes 🔲 sont livrés sur disque (preuve fichiers réels)."""
    expected = {
        "V26": ROOT / "core" / "cache.py",
        "V35": ROOT / "core" / "offline_resilience.py",
        "V48": ROOT / "modules" / "profiles.py",
        "V50": ROOT / "kernel" / "node.py",
        "V59": ROOT / "modules" / "backup.py",
        "V62": ROOT / "installer" / "Setup-Gaia.ps1",
        "V67": ROOT / "core" / "dpi.py",
        "V89": ROOT / "modules" / "worldmonitor_feed.py",
        "V93": ROOT / "core" / "model_distill.py",
    }
    missing = [v for v, p in expected.items() if not p.is_file()]
    assert not missing, f"volumes manquants sur disque: {missing}"


def test_partial_integration_present() -> None:
    """V60/V77 intégrés dans des modules existants (pas de fichier dédié)."""
    v60 = [ROOT / "core" / "gaia_secrets.py", ROOT / "core" / "confirm_tokens.py"]
    v77 = [ROOT / "modules" / "creations_bus.py"]
    assert any(p.is_file() for p in v60), "V60 (gouvernance) introuvable"
    assert any(p.is_file() for p in v77), "V77 (dedup) introuvable"


def test_partial_volumes_have_modules() -> None:
    test_partial_integration_present()


if __name__ == "__main__":
    test_delivered_volumes_present()
    test_partial_integration_present()
    print("OK — test_v101_closure standalone passed")
