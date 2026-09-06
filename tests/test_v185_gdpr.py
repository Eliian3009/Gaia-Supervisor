"""tests/test_v185_gdpr.py — V185 : RGPD.

Valide core/gdpr.py (bac à sable GAIA_BASE temp, isolé) :
  1. anonymize() produit un hash irréversible (longueur fixe, stable).
  2. consent_register/consent_status tracent les consentements.
  3. erase_user_data() REFUSE sans confirm=True (Trust=0).
  4. erase_user_data(confirm=True) supprime le profil multiuser.
  5. data_inventory() liste les catégories de données détenues.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_gdpr_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    (base / "config").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_anonymize_irreversible():
    from core import gdpr as gp
    h1 = gp.anonymize("julien.dupont@gmail.com")
    h2 = gp.anonymize("julien.dupont@gmail.com")
    assert h1 == h2  # stable
    assert len(h1) == 16
    assert "julien" not in h1  # irréversible


def test_consent():
    from core import gdpr as gp
    gp.consent_register("julien", "analytics", True)
    st = gp.consent_status("julien")
    assert st["consent"].get("analytics") is True


def test_erase_refuse_sans_confirm():
    from core import gdpr as gp
    r = gp.erase_user_data("julien")
    assert r.get("ok") is False
    assert "confirm" in r.get("error", "")


def test_erase_avec_confirm():
    base = _sandbox()
    try:
        from core import gdpr as gp
        from core import multiuser as mu
        mu.add_user("julien", "user", "pwd")
        r = gp.erase_user_data("julien", confirm=True)
        assert r.get("ok") is True
        assert "multiuser" in r["removed"]
        # l'utilisateur n'existe plus
        assert mu.get_user("julien").get("ok") is False
    finally:
        _cleanup(base)


def test_inventory():
    base = _sandbox()
    try:
        from core import gdpr as gp
        inv = gp.data_inventory()
        assert inv["ok"] is True
        assert "memory" in inv["inventory"]
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_anonymize_irreversible()
    test_consent()
    test_erase_refuse_sans_confirm()
    test_erase_avec_confirm()
    test_inventory()
    print("OK — test_v185_gdpr standalone passed")