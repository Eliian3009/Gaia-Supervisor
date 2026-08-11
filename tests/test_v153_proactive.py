"""tests/test_v153_proactive.py — V153 : Ga-ia proactive.

Valide core/proactive.py (bac à sable GAIA_BASE temp, isolé) :
  1. maybe_suggest() respecte la fenêtre : rien si suggestion récente.
  2. suggest_now() force une suggestion (générateur injecté) et persiste.
  3. ack() : la suggestion reconnue ne revient plus (même force).
  4. Un générateur qui lève n'est pas bloquant (Trust=0, jamais de crash).
  5. Le générateur backup propose si aucun backup (V146 intégré).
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
    base = Path(tempfile.mkdtemp(prefix="hv_proactive_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _gen_ok():
    return lambda: {"id": "pro_test_1", "type": "test", "message": "suggestion test"}


def test_maybe_suggest_fenetre_silence():
    base = _sandbox()
    try:
        from core import proactive as pa
        # jamais suggéré -> possible
        sug = pa.suggest_now(_generators=[_gen_ok()])
        assert sug is not None and sug["id"] == "pro_test_1"
        # juste suggéré -> fenêtre de silence (rien pendant 4 h)
        assert pa.maybe_suggest(_generators=[_gen_ok()]) is None
    finally:
        _cleanup(base)


def test_suggest_now_persiste():
    base = _sandbox()
    try:
        from core import proactive as pa
        sug = pa.suggest_now(_generators=[_gen_ok()])
        assert sug is not None
        assert len(pa.history()) == 1
        st = pa.stats()
        assert st["suggestions"] == 1
    finally:
        _cleanup(base)


def test_ack_empeche_resuggestion():
    base = _sandbox()
    try:
        from core import proactive as pa
        sug = pa.suggest_now(_generators=[_gen_ok()])
        assert sug is not None
        r = pa.ack(sug["id"])
        assert r["ok"] is True
        # même générateur forcé : ne revient pas (acknowledged)
        assert pa.suggest_now(_generators=[_gen_ok()]) is None
    finally:
        _cleanup(base)


def test_generateur_qui_leve_pas_bloquant():
    base = _sandbox()
    try:
        from core import proactive as pa
        def boom():
            raise RuntimeError("boom")
        def ok():
            return {"id": "pro_ok_1", "type": "test", "message": "ok"}
        sug = pa.suggest_now(_generators=[boom, ok])
        assert sug is not None and sug["id"] == "pro_ok_1"
    finally:
        _cleanup(base)


def test_generateur_backup_reel():
    base = _sandbox()
    try:
        from core import proactive as pa
        from core import gaia_backup as gb
        # aucun backup dans le sandbox -> suggestion backup
        sug = pa.suggest_now(_generators=[pa._suggestion_backup])
        assert sug is not None
        assert sug["type"] == "backup"
        # après un backup -> plus de suggestion backup
        (base / "config").mkdir(exist_ok=True)
        (base / "config" / "gaia.json").write_text('{"a": 1}', encoding="utf-8")
        gb.backup(tag="test")
        assert pa.suggest_now(_generators=[pa._suggestion_backup]) is None
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_maybe_suggest_fenetre_silence()
    test_suggest_now_persiste()
    test_ack_empeche_resuggestion()
    test_generateur_qui_leve_pas_bloquant()
    test_generateur_backup_reel()
    print("OK — test_v153_proactive standalone passed")
