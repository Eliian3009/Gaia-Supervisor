"""tests/test_v154_feedback_learning.py — V154 : auto-apprentissage feedback.

Valide core/feedback_learning.py + extension intent_router.train_and_eval :
  1. report_feedback valide l'intent et met en file (persiste).
  2. Intent inconnu -> refusé (Trust=0, pas de pollution du dataset).
  3. Déduplication : même feedback (texte+intent) ignoré.
  4. retrain() ré-entraîne le routeur : une phrase corrigée est ensuite
     routée vers le BON intent (auto-apprentissage réel).
  5. Boucle : après retrain, la file est vide et processed augmente.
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
    base = Path(tempfile.mkdtemp(prefix="hv_fb_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def test_report_feedback_valide():
    base = _sandbox()
    try:
        from core import feedback_learning as fl
        r = fl.report_feedback("météo à Lyon", "meteo")
        assert r.get("ok") is True and r.get("dedup") is False, r
        assert fl.pending_count() == 1
        # persistance
        assert fl.stats()["pending"] == 1
    finally:
        _cleanup(base)


def test_intent_inconnu_refuse():
    base = _sandbox()
    try:
        from core import feedback_learning as fl
        r = fl.report_feedback("délire bizarre", "intent_inexistant")
        assert r.get("ok") is False
        assert "intent" in r.get("error", "")
        assert fl.pending_count() == 0
    finally:
        _cleanup(base)


def test_dedup():
    base = _sandbox()
    try:
        from core import feedback_learning as fl
        fl.report_feedback("météo à Lyon", "meteo")
        r2 = fl.report_feedback("météo à Lyon", "meteo")
        assert r2.get("ok") is True and r2.get("dedup") is True, r2
        assert fl.pending_count() == 1
    finally:
        _cleanup(base)


def test_retrain_apprend_reellement():
    base = _sandbox()
    # restaure le dataset global après le test (pas de pollution inter-tests)
    from core import intent_router as ir
    before = {k: len(v) for k, v in ir._DATASET.items()}
    try:
        from core import feedback_learning as fl
        # une phrase rare pour "meteo" que le routeur rate au départ
        phrase = "parapluie nécessaire demain à Marseille"
        # 1) feedback + retrain
        fl.report_feedback(phrase, "meteo")
        r = fl.retrain()
        assert r.get("ok") is True, r
        assert r["processed"] >= 1
        # 2) le routeur recharge (hash dataset changé) et route la phrase
        r2 = ir.route(phrase)
        assert r2.get("ok") is True
        assert r2["intent"] == "meteo", r2
        # 3) file vidée, processed enregistré
        st = fl.stats()
        assert st["pending"] == 0
        assert st["processed"] >= 1
        assert st["retrains"] >= 1
    finally:
        # restaure le dataset (retire les phrases ajoutées par retrain)
        for k, n in before.items():
            del ir._DATASET[k][n:]
        _cleanup(base)


def test_retrain_sans_feedback_neutre():
    base = _sandbox()
    try:
        from core import feedback_learning as fl
        r = fl.retrain()
        assert r.get("ok") is True
        assert r["processed"] == 0
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_report_feedback_valide()
    test_intent_inconnu_refuse()
    test_dedup()
    test_retrain_apprend_reellement()
    test_retrain_sans_feedback_neutre()
    print("OK — test_v154_feedback_learning standalone passed")
