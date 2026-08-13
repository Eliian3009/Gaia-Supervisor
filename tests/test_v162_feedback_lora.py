"""tests/test_v162_feedback_lora.py — V162 : feedback → LoRA.

Valide core/feedback_lora.py (bac à sable GAIA_BASE temp, isolé, SANS GPU) :
  1. collect() exporte les feedbacks traités (V154) sans doublon.
  2. export_dataset() produit des paires {in, out} train/test.
  3. fine_tune() refuse proprement sans feedback (pas de GPU burn).
  4. last_run() / stats() suivent les exécutions.
  5. export_dataset() après collect est stable (idempotent).
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_fl_"))
    (base / "state").mkdir(parents=True, exist_ok=True)
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _seed_feedbacks(base):
    """Enregistre 3 feedbacks traités via V154 (source de vérité)."""
    from core import feedback_learning as fl
    fl.report_feedback("parapluie nécessaire demain à Marseille", "meteo")
    fl.report_feedback("lumières du bureau trop fortes", "domotique")
    fl.report_feedback("rappelle-moi l'appel de 15h", "agenda")
    fl.retrain()  # les marque processed


def test_collect_exporte_sans_doublon():
    base = _sandbox()
    try:
        _seed_feedbacks(base)
        from core import feedback_lora as fbl
        r = fbl.collect()
        assert r.get("ok") is True
        assert r["added"] == 3
        assert r["total"] == 3
        # idempotent : collect à nouveau n'ajoute rien
        r2 = fbl.collect()
        assert r2["added"] == 0
    finally:
        _cleanup(base)


def test_export_dataset_paires():
    base = _sandbox()
    try:
        _seed_feedbacks(base)
        from core import feedback_lora as fbl
        ds = fbl.export_dataset()
        assert ds.get("ok") is True
        assert ds["count"] == 3
        assert len(ds["train"]) + len(ds["test"]) == 3
        assert all("in" in e and "out" in e for e in ds["train"] + ds["test"])
        # la paire contient le texte du feedback
        train_texts = " ".join(e["in"] for e in ds["train"])
        assert "parapluie" in train_texts or "lumières" in train_texts
    finally:
        _cleanup(base)


def test_fine_tune_sans_feedback_refuse():
    base = _sandbox()
    try:
        from core import feedback_lora as fbl
        r = fbl.fine_tune()
        assert r.get("ok") is False
        assert "feedback" in r.get("error", "")
    finally:
        _cleanup(base)


def test_stats_et_last_run():
    base = _sandbox()
    try:
        _seed_feedbacks(base)
        from core import feedback_lora as fbl
        fbl.collect()
        st = fbl.stats()
        assert st["exported"] == 3
        assert st["runs"] == 0
        assert fbl.last_run() is None
    finally:
        _cleanup(base)


def test_export_idempotent():
    base = _sandbox()
    try:
        _seed_feedbacks(base)
        from core import feedback_lora as fbl
        d1 = fbl.export_dataset()
        d2 = fbl.export_dataset()
        assert d1["count"] == d2["count"] == 3
        assert d1["train"] == d2["train"]
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_collect_exporte_sans_doublon()
    test_export_dataset_paires()
    test_fine_tune_sans_feedback_refuse()
    test_stats_et_last_run()
    test_export_idempotent()
    print("OK — test_v162_feedback_lora standalone passed")