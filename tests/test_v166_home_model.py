"""tests/test_v166_home_model.py — V166 : modèle maison v2.

Valide modules/home_model.py SANS GPU (CI) :
  1. status() expose le rapport LoRA (ppl_base/ppl_lora) sans chargement.
  2. load() refuse proprement sans CUDA (message clair, pas de crash).
  3. generate() sans adaptateur -> erreur propre.
  4. _adapter_dir() suit GAIA_BASE env (zéro chemin en dur).
  5. unload() est sans danger même non chargé.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "modules") not in sys.path:
    sys.path.insert(0, str(ROOT / "modules"))


def _sandbox():
    base = Path(tempfile.mkdtemp(prefix="hv_hm_"))
    os.environ["GAIA_BASE"] = str(base)
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)


def _make_adapter(base):
    d = base / "models" / "lora_gaia"
    d.mkdir(parents=True)
    (d / "adapter_config.json").write_text('{"r": 8}', encoding="utf-8")
    import json
    (d / "report.json").write_text(json.dumps(
        {"ppl_base": 47.73, "ppl_lora": 5.69, "delta_ppl": -42.04}),
        encoding="utf-8")
    return d


@pytest.mark.slow
def test_status_rapport_loRA():
    base = _sandbox()
    try:
        _make_adapter(base)
        from modules import home_model as hm
        st = hm.status()
        assert st["ppl_base"] == 47.73
        assert st["ppl_lora"] == 5.69
        assert st["loaded"] is False
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_load_refuse_sans_cuda(monkeypatch):
    base = _sandbox()
    try:
        _make_adapter(base)
        # simule l'absence de CUDA (le venv CI a torch cu121)
        import torch
        monkeypatch.setattr(torch, "cuda", type("_C", (), {
            "is_available": staticmethod(lambda: False)}))
        from modules import home_model as hm
        r = hm.load()
        assert r.get("ok") is False
        assert "CUDA" in r.get("error", "")
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_generate_sans_adaptateur_propre(monkeypatch):
    base = _sandbox()
    try:
        import torch
        monkeypatch.setattr(torch, "cuda", type("_C", (), {
            "is_available": staticmethod(lambda: False)}))
        from modules import home_model as hm
        # pas d'adaptateur dans le sandbox -> erreur claire (pas de GPU burn)
        r = hm.generate("test")
        assert r.get("ok") is False
        assert "adaptateur" in r.get("error", "") or "CUDA" in r.get("error", "")
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_adapter_dir_suit_env():
    base = _sandbox()
    try:
        d = _make_adapter(base)
        from modules import home_model as hm
        got = hm._adapter_dir()
        assert got is not None
        assert str(base) in str(got)
        assert (got / "adapter_config.json").is_file()
        # sans adaptateur -> None (pas d'erreur)
        os.environ["GAIA_BASE"] = str(Path(tempfile.mkdtemp(prefix="hv_hm2_")))
        assert hm._adapter_dir() is None
    finally:
        _cleanup(base)


@pytest.mark.slow
def test_unload_sans_danger():
    base = _sandbox()
    try:
        from modules import home_model as hm
        r = hm.unload()  # jamais chargé
        assert r.get("ok") is True
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_status_rapport_loRA()
    test_load_refuse_sans_cuda()
    test_generate_sans_adaptateur_propre()
    test_adapter_dir_suit_env()
    test_unload_sans_danger()
    print("OK — test_v166_home_model standalone passed")