"""tests/test_v168_auto_diag.py — V168 : auto-diagnostic.

Valide core/auto_diag.py (zéro service requis — timeouts courts, pas de crash) :
  1. run() exécute tous les checkers et retourne un score 0..100.
  2. Chaque checker retourne {ok, status, detail, fix} — jamais d'exception.
  3. check_tcp() : un port fermé -> ok False proprement.
  4. check_disk() retourne un détail numérique.
  5. Un checker en panne (mock) ne fait pas planter run().
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_run_score_borne():
    from core import auto_diag as ad
    r = ad.run()
    assert 0 <= r["score"] <= 100
    assert r["verdict"] in ("nominal", "dégradé", "critique")
    assert set(r["checks"].keys()) == {"ollama", "qdrant", "peer", "disk",
                                       "backup", "camera"}
    assert "fixes" in r


def test_checkers_retournent_contrat():
    from core import auto_diag as ad
    for name, fn_name in ad._CHECKERS:
        fn = getattr(ad, fn_name)
        try:
            r = fn()
            assert set(r.keys()) == {"ok", "status", "detail", "fix"}, (name, r)
        except Exception as exc:
            raise AssertionError(f"{name} a levé: {exc}")


def test_port_ferme_ko():
    from core import auto_diag as ad
    # port 1 = fermé quasi certain ; timeout court
    ok = ad._tcp("127.0.0.1", 1, timeout=0.5)
    assert ok is False


def test_check_disk_detail():
    from core import auto_diag as ad
    r = ad.check_disk()
    assert "Go" in r["detail"]
    assert r["ok"] in (True, False)


def test_checker_en_panne_ne_casse_pas_run(monkeypatch):
    from core import auto_diag as ad
    def boom():
        raise RuntimeError("service KO")
    monkeypatch.setattr(ad, "check_ollama", boom)
    monkeypatch.setattr(ad, "check_qdrant", boom)
    r = ad.run()
    assert r["ok"] in (True, False)  # pas d'exception, score calculé
    assert r["checks"]["ollama"]["ok"] is False
    assert r["checks"]["ollama"]["status"] == "ko"


if __name__ == "__main__":
    test_run_score_borne()
    test_checkers_retournent_contrat()
    test_port_ferme_ko()
    test_check_disk_detail()
    test_checker_en_panne_ne_casse_pas_run()
    print("OK — test_v168_auto_diag standalone passed")
