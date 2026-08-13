"""tests/test_v193_degraded.py — V193 : mode dégradé offline.

Valide core/degraded_mode.py (zéro réseau réel, mocks) :
  1. check_deps() retourne l'état sans lever (Ollama/network mockés).
  2. is_degraded() True si Ollama down (mock).
  3. local_answer() répond sans LLM (heure/lumière/backup/fallback).
  4. set_mode('offline') force le mode dégradé.
  5. set_mode('auto') restaure le mode automatique.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _mock(monkeypatch, ollama_up=True, net_up=True):
    import core.degraded_mode as dm
    monkeypatch.setattr(dm, "_ollama_up", lambda: ollama_up)
    monkeypatch.setattr(dm, "_net_up", lambda: net_up)


def test_check_deps_sans_lever(monkeypatch):
    _mock(monkeypatch, ollama_up=True, net_up=True)
    from core import degraded_mode as dm
    r = dm.check_deps()
    assert r["ok"] is True
    assert "ollama" in r and "network" in r


def test_is_degraded_ollama_down(monkeypatch):
    _mock(monkeypatch, ollama_up=False, net_up=True)
    from core import degraded_mode as dm
    assert dm.is_degraded() is True


def test_local_answer_sans_llm():
    from core import degraded_mode as dm
    dm.set_mode("offline")
    r1 = dm.local_answer("Quelle heure il est ?")
    assert r1["source"] == "local" and ":" in r1["text"]  # format HH:MM
    r2 = dm.local_answer("allume la lumière")
    assert "lumière" in r2["text"]
    r3 = dm.local_answer("fais un backup")
    assert "backup" in r3["text"]
    r4 = dm.local_answer("dis moi une blague")
    assert r4.get("fallback") is True
    dm.set_mode("auto")


def test_set_mode_offline():
    from core import degraded_mode as dm
    r = dm.set_mode("offline")
    assert r["ok"] is True
    assert dm.is_degraded() is True
    dm.set_mode("auto")


def test_set_mode_auto():
    from core import degraded_mode as dm
    dm.set_mode("offline")
    dm.set_mode("auto")
    assert dm.is_degraded() in (True, False)  # peu importe, pas d'exception
    assert dm.status()["forced"] is None


if __name__ == "__main__":
    test_check_deps_sans_lever()
    test_is_degraded_ollama_down()
    test_local_answer_sans_llm()
    test_set_mode_offline()
    test_set_mode_auto()
    print("OK — test_v193_degraded standalone passed")
