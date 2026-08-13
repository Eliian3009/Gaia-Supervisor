"""modules/home_model.py — V166 : modèle maison v2 (inférence).

Sert le modèle maison = Phi-3-mini + adaptateur LoRA domaine Gaia (V131,
ppl 47.7 → 5.7) comme service d'inférence local, chargé paresseusement
(premier appel) et gardé en mémoire pour les appels suivants.

  - generate(prompt, max_new_tokens, temperature) -> texte généré
  - answer(question)          : réponse courte en français (ton Gaia)
  - status()                  : modèle chargé ? ppl ? GPU ? chemin
  - unload()                  : libère la VRAM (retour au routeur V165)

Dégradations (Trust=0) :
  - Pas de CUDA          -> retour {ok: False, error: "CUDA requis"} sans crash
  - Adaptateur absent    -> message clair (lancer modules/lora_finetune.py)
  - Génération en échec  -> erreur propre, jamais de boucle

Le prompt suit le format Phi-3 (<|user|>/<|assistant|>) utilisé à l'entraînement.
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, Optional

_lock = threading.RLock()
_model = None
_tokenizer = None
_loaded_at: Optional[float] = None


def _base_model_id() -> str:
    return os.environ.get("LORA_MODEL", "microsoft/Phi-3-mini-4k-instruct")


def _adapter_dir() -> Optional[Path]:
    env = os.environ.get("GAIA_BASE")
    if env:
        base = Path(env)
    else:
        try:
            import gaia_common as gc
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        except Exception:
            base = Path.cwd()
    d = base / "models" / "lora_gaia"
    return d if d.is_dir() and (d / "adapter_config.json").is_file() else None


def _report() -> Optional[Dict[str, Any]]:
    d = _adapter_dir()
    if d is None:
        return None
    rp = d / "report.json"
    if rp.is_file():
        import json
        try:
            return json.loads(rp.read_text(encoding="utf-8"))
        except Exception:
            pass
    return None


def load() -> Dict[str, Any]:
    """Charge le modèle fusionné (base + adaptateur LoRA). Idempotent."""
    global _model, _tokenizer, _loaded_at
    with _lock:
        if _model is not None:
            return {"ok": True, "loaded": True, "cached": True}
    try:
        import torch
        if not torch.cuda.is_available():
            return {"ok": False, "error": "CUDA indisponible (V166 requiert GPU)"}
    except Exception as exc:
        return {"ok": False, "error": f"torch: {exc}"}
    adapter = _adapter_dir()
    if adapter is None:
        return {"ok": False,
                "error": "adaptateur LoRA absent — lance: python modules/lora_finetune.py --steps 60"}
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from peft import PeftModel
        import torch
        base = AutoModelForCausalLM.from_pretrained(
            _base_model_id(), torch_dtype=torch.float16, device_map="cuda",
            attn_implementation="eager")
        model = PeftModel.from_pretrained(base, str(adapter))
        model = model.merge_and_unload().eval()
        tok = AutoTokenizer.from_pretrained(_base_model_id(), trust_remote_code=True)
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        with _lock:
            _model, _tokenizer, _loaded_at = model, tok, time.time()
        return {"ok": True, "loaded": True, "cached": False,
                 "adapter": str(adapter)}
    except Exception as exc:
        return {"ok": False, "error": f"chargement: {exc}"}


def generate(prompt: str, max_new_tokens: int = 128,
             temperature: float = 0.7) -> Dict[str, Any]:
    """Génère du texte avec le modèle maison. Charge au premier appel."""
    if _model is None:
        r = load()
        if not r.get("ok"):
            return r
    try:
        import torch
        inputs = _tokenizer(prompt, return_tensors="pt",
                            truncation=True, max_length=1024)
        input_ids = inputs["input_ids"].to("cuda")
        attn = inputs["attention_mask"].to("cuda")
        with torch.no_grad():
            out = _model.generate(
                input_ids=input_ids, attention_mask=attn,
                max_new_tokens=max_new_tokens,
                temperature=temperature, do_sample=temperature > 0,
                pad_token_id=_tokenizer.eos_token_id)
        text = _tokenizer.decode(out[0][input_ids.shape[1]:],
                                 skip_special_tokens=True).strip()
        return {"ok": True, "text": text, "tokens": int(out.shape[1] - input_ids.shape[1]),
                "model": "phi3-lora-gaia"}
    except Exception as exc:
        return {"ok": False, "error": f"génération: {exc}"}


def answer(question: str) -> Dict[str, Any]:
    """Réponse courte en français, ton Gaia (prompt entraînement V131)."""
    prompt = (f"<|user|>\n{question}\n<|assistant|>\n")
    r = generate(prompt, max_new_tokens=96, temperature=0.6)
    return r


def unload() -> Dict[str, Any]:
    global _model, _tokenizer, _loaded_at
    with _lock:
        _model, _tokenizer, _loaded_at = None, None, None
    import gc as _gc
    _gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass
    return {"ok": True, "unloaded": True}


def status() -> Dict[str, Any]:
    rpt = _report()
    loaded = _model is not None
    return {
        "module": "home_model.py",
        "loaded": loaded,
        "loaded_since": _loaded_at,
        "adapter": str(_adapter_dir()) if _adapter_dir() else None,
        "ppl_base": rpt.get("ppl_base") if rpt else None,
        "ppl_lora": rpt.get("ppl_lora") if rpt else None,
        "delta_ppl": rpt.get("delta_ppl") if rpt else None,
        "model": "phi3-mini + lora_gaia (v2)" if rpt else "non entraîné",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
