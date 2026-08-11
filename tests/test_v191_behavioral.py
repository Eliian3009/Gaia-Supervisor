"""tests/test_v191_behavioral.py — V191 : analyse comportementale.

Valide core/behavioral.py (bac à sable GAIA_BASE temp, isolé) :
  1. record_event() anonymise (pas de champ personnel, horodatage seul).
  2. patterns() détecte l'action récurrente + créneau.
  3. suggest() propose l'action habituelle au créneau (mock heure).
  4. export_behavior() ne contient aucune donnée personnelle.
  5. _MAX_EVENTS borne la croissance (truncate).
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_beh_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_record_anonyme():
    base = _sandbox()
    try:
        from core import behavioral as bh
        r = bh.record_event("julien", "allume_lumiere",
                             ctx={"intent": "x", "private_field": "secret"})
        assert r["ok"] is True
        data = bh._load()
        evt = data["events"][0]
        assert "private_field" not in evt
        assert evt["action"] == "allume_lumiere"
        assert evt["hour"] is not None
    finally:
        _cleanup(base)


def test_patterns():
    base = _sandbox()
    try:
        from core import behavioral as bh
        for _ in range(5):
            bh.record_event("julien", "allume_lumiere")
        bh.record_event("julien", "eteint_lumiere")
        p = bh.patterns("julien")
        assert p["ok"] is True
        actions = {h["type"]: h for h in p["habits"]}
        assert actions["action_recurrente"]["action"] == "allume_lumiere"
    finally:
        _cleanup(base)


def test_suggest_creneau():
    base = _sandbox()
    try:
        from core import behavioral as bh
        # force l'heure via monkeypatch datetime
        import core.behavioral as B
        import datetime as dt
        class FakeNow(dt.datetime):
            @classmethod
            def now(cls, *a, **k):
                return dt.datetime(2026, 1, 1, 8, 0, 0)
        B.datetime = FakeNow
        bh.record_event("julien", "allume_lumiere")  # enregistré à 8h
        s = bh.suggest("julien")
        assert s["suggestion"] == "allume_lumiere"
    finally:
        _cleanup(base)


def test_export_sans_perso():
    base = _sandbox()
    try:
        from core import behavioral as bh
        bh.record_event("julien", "scan_reseau", ctx={"intent": "secu"})
        exp = bh.export_behavior("julien")
        assert exp["ok"] is True
        for e in exp["events"]:
            # anonymisé : pas de champ hors {action,hour,dow,ts,user}
            assert set(e.keys()) <= {"action", "hour", "dow", "ts", "user"}
    finally:
        _cleanup(base)


def test_borne_max():
    base = _sandbox()
    try:
        from core import behavioral as bh
        import core.behavioral as B
        B._MAX_EVENTS = 10  # réduit pour le test
        for i in range(25):
            bh.record_event("julien", f"act_{i}")
        data = bh._load()
        assert len(data["events"]) <= 10
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_record_anonyme()
    test_patterns()
    test_suggest_creneau()
    test_export_sans_perso()
    test_borne_max()
    print("OK — test_v191_behavioral standalone passed")
