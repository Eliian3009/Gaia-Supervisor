"""
model_distill.py — Sélection & quantification de modèles légers (Volume 93).

Ca ne FAIT pas de distillation (nécessite GPU/training) — ça fournit un utilitaire
offline pour :
  - recommander un modèle "distillé/léger" adapté à un périphérique (edge vs puissant)
    à partir d'une table locale de correspondances (pas d'appel réseau).
  - estimer le gain de taille d'une quantification (q4_K_M, q8_0, f16) vs fp16.
  - lister les GGUF quantifiés disponibles dans un dossier local (gc.cfg).

Aligné avec la pratique Ollama/llama.cpp : les modèles "distillés" (ex: ...-mini,
...-distill, Qwen2.5-Coder) sont choisis par préférence edge ; la quantification
GGUF (q4_K_M etc.) réduit la taille ~4x vs fp16.

Trust=0 / offline : aucune dépendance réseau ; table locale + scan de dossier.
"""
from __future__ import annotations

import os
import re
from typing import Dict, Any, List, Optional


# table de correspondance device -> modèle recommandé (offline, éditable)
_DEVICE_MODEL_TABLE = {
    "edge": ["qwen2.5:0.5b", "qwen2.5:1.5b", "gemma2:2b", "phi3:mini"],
    "mini_pc": ["qwen2.5:3b", "qwen2.5:7b", "gemma2:9b"],
    "puissant": ["qwen2.5:14b", "qwen2.5:32b", "gemma4:12b", "llama3.1:70b"],
}

# facteurs d'approximation de taille vs fp16 (GB -> GB) par type de quantization
_QUANT_FACTOR = {
    "q2_K": 0.27, "q3_K": 0.32, "q4_0": 0.40, "q4_K_M": 0.45,
    "q5_0": 0.50, "q5_K_M": 0.55, "q6_K": 0.65, "q8_0": 0.85,
    "f16": 1.0, "fp16": 1.0, "f32": 2.0, "fp32": 2.0,
}


def recommend(device: str = "mini_pc", task: str = "chat") -> Dict[str, Any]:
    """Recommande un modèle léger pour `device` (edge/mini_pc/puissant)."""
    dev = (device or "mini_pc").lower()
    table = _DEVICE_MODEL_TABLE.get(dev, _DEVICE_MODEL_TABLE["mini_pc"])
    return {
        "device": dev,
        "task": task,
        "recommended": table[0],
        "options": table,
        "note": "modèles distillés/edge privilégiés pour économiser RAM/VRAM",
    }


def quant_estimate(fp16_gb: float, quant: str = "q4_K_M") -> Dict[str, Any]:
    """Estime la taille après quantification GGUF (approximation locale)."""
    try:
        fp16 = float(fp16_gb)
    except Exception:
        return {"ok": False, "error": "fp16_gb invalide"}
    f = _QUANT_FACTOR.get(quant, 1.0)
    out = round(fp16 * f, 2)
    return {
        "ok": True,
        "fp16_gb": fp16,
        "quant": quant,
        "estimated_gb": out,
        "ratio": round(f, 2),
        "saved_gb": round(fp16 - out, 2),
    }


def list_gguf(folder: str = "") -> List[Dict[str, Any]]:
    """Liste les GGUF quantifiés disponibles dans `folder` (gc.cfg('models') par défaut)."""
    if not folder:
        try:
            import gaia_common as gc
            folder = str(gc.cfg("base_models", ""))
        except Exception:
            folder = ""
    if not folder or not os.path.isdir(folder):
        return []
    out = []
    for root, _, files in os.walk(folder):
        for fn in files:
            if fn.lower().endswith(".gguf"):
                path = os.path.join(root, fn)
                m = re.search(r"(q\d+[_\w]*|f16|fp16|f32|fp32)", fn.lower())
                out.append({
                    "name": fn,
                    "quant": m.group(1) if m else "unknown",
                    "size_mb": round(os.path.getsize(path) / 1e6, 1),
                })
    return out


def status() -> Dict[str, Any]:
    return {
        "module": "model_distill.py",
        "devices": list(_DEVICE_MODEL_TABLE.keys()),
        "quants": list(_QUANT_FACTOR.keys()),
    }


if __name__ == "__main__":
    print(recommend("edge"))
    print(quant_estimate(30, "q4_K_M"))
    print("status:", status())
