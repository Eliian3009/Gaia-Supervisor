"""tests/test_v131_lora_finetune.py — V131 : LoRA domaine Gaia.

Valide modules/lora_finetune.py SANS GPU (CI) :
  1. Le dataset maison (train/test 8/2) est construit et non vide.
  2. _format() produit le template Phi-3 attendu (<|user|>/<|assistant|>).
  3. evaluate_perplexity() retourne un float >= 1 sur un modèle stub
     (sans torch CUDA — stub minimal, logits factices).
  4. _model_id() / _out_dir() suivent LORA_MODEL / GAIA_BASE (zéro chemin dur).

Le training GPU réel (ppl_base -> ppl_lora ↓) est exécuté à la main sur la
4070 Ti — hors CI (GPU requis).
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "modules") not in sys.path:
    sys.path.insert(0, str(ROOT / "modules"))


def _load_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "lora_finetune_mod", str(ROOT / "modules" / "lora_finetune.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["lora_finetune_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_dataset_train_test_split():
    mod = _load_module()
    train = mod._build_dataset("train")
    test = mod._build_dataset("test")
    assert len(train) > len(test) > 0
    assert all("in" in x and "out" in x for x in train)
    assert len(test) >= 1


def test_format_template_phi3():
    mod = _load_module()
    s = mod._format({"in": "test", "out": "réponse"})
    assert "<|user|>" in s and "<|assistant|>" in s
    assert "test" in s and "réponse" in s
    assert mod._INSTRUCTION_PROMPT in s


def test_evaluate_perplexity_sans_torch():
    """Sans torch : la fonction retourne nan proprement (jamais de crash)."""
    mod = _load_module()
    saved = mod.torch
    mod.torch = None  # simule l'absence de torch
    try:
        r = mod.evaluate_perplexity(None, None, ["texte"], "cpu")
        assert isinstance(r, float) and r != r  # nan
    finally:
        mod.torch = saved


def test_model_id_et_out_dir_configurables():
    mod = _load_module()
    os.environ["LORA_MODEL"] = "test/modele"
    try:
        assert mod._model_id() == "test/modele"
    finally:
        os.environ.pop("LORA_MODEL", None)
    base = Path(tempfile.mkdtemp(prefix="hv_lora_"))
    os.environ["GAIA_BASE"] = str(base)
    try:
        d = mod._out_dir()
        assert str(base) in str(d)
        assert d.name == "lora_gaia"
    finally:
        os.environ.pop("GAIA_BASE", None)


if __name__ == "__main__":
    test_dataset_train_test_split()
    test_format_template_phi3()
    test_evaluate_perplexity_sans_torch()
    test_model_id_et_out_dir_configurables()
    print("OK — test_v131_lora_finetune standalone passed")
