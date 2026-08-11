"""tests/test_v151_episodic_memory.py — V151 : mémoire épisodique.

Valide core/episodic_memory.py (bac à sable GAIA_BASE temp, isolé) :
  1. record() ajoute un événement daté (id + ts) et persiste.
  2. recall() retrouve par similarité (requête proche -> événement pertinent).
  3. timeline() retourne les événements récents, plus récents d'abord.
  4. Fenêtre temporelle : un événement plus vieux que `hours` n'est pas rappelé.
  5. consolidate() fusionne les vieux événements similaires (compteur).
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
    base = Path(tempfile.mkdtemp(prefix="hv_episodic_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_record_persiste():
    base = _sandbox()
    try:
        from core import episodic_memory as em
        r = em.record("detection", "personne dans le salon", tags=["camera"])
        assert r.get("ok") is True
        assert r["id"].startswith("e")
        assert em.stats()["events"] == 1
        # persistance disque
        em2 = em  # même module, mais relit depuis le disque à chaque appel
        assert em2.stats()["events"] == 1
    finally:
        _cleanup(base)


def test_recall_par_similarite():
    base = _sandbox()
    try:
        from core import episodic_memory as em
        em.record("detection", "personne dans le salon", tags=["camera"])
        em.record("meteo", "il pleut à paris", tags=["meteo"])
        r = em.recall("qui était dans le salon ?", hours=24, top_k=5)
        assert r["ok"] is True and r["count"] >= 1
        assert "detection" in r["events"][0]["evt"]
        # requête sans rapport -> aucun événement pertinent
        r2 = em.recall("recette de cuisine", hours=24)
        assert r2["count"] == 0
    finally:
        _cleanup(base)


def test_timeline_ordre():
    base = _sandbox()
    try:
        from core import episodic_memory as em
        em.record("a", "premier")
        time.sleep(0.05)
        em.record("b", "second")
        tl = em.timeline(hours=1, limit=10)
        assert [e["evt"] for e in tl] == ["b", "a"]  # plus récent d'abord
    finally:
        _cleanup(base)


def test_fenetre_temporelle():
    base = _sandbox()
    try:
        from core import episodic_memory as em
        # événement vieux de 3 h : window 1 h -> exclu
        old = time.time() - 3 * 3600
        with open(em._state_path(), "w", encoding="utf-8") as f:
            import json
            json.dump({"events": [{"id": "e_old", "ts": old, "evt": "reboot",
                                   "detail": "", "tags": []}]}, f)
        r = em.recall("reboot", hours=1)
        assert r["count"] == 0
        r2 = em.recall("reboot", hours=6)
        assert r2["count"] == 1
    finally:
        _cleanup(base)


def test_consolidation():
    base = _sandbox()
    try:
        from core import episodic_memory as em
        old = time.time() - 30 * 3600  # > 24 h
        events = [
            {"id": "e1", "ts": old, "evt": "detection caméra salon", "detail": "", "tags": []},
            {"id": "e2", "ts": old - 60, "evt": "detection caméra salon", "detail": "bis", "tags": []},
            {"id": "e3", "ts": time.time(), "evt": "frais", "detail": "", "tags": []},
        ]
        with open(em._state_path(), "w", encoding="utf-8") as f:
            import json
            json.dump({"events": events, "consolidations": 0}, f)
        r = em.consolidate(max_age_h=24, keep=200)
        assert r["ok"] is True
        assert r["merged"] == 1
        remaining = em.stats()["events"]
        assert remaining == 2  # 2 vieux fusionnés -> 1 + 1 frais
        assert em.stats()["consolidations"] == 1
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_record_persiste()
    test_recall_par_similarite()
    test_timeline_ordre()
    test_fenetre_temporelle()
    test_consolidation()
    print("OK — test_v151_episodic_memory standalone passed")
