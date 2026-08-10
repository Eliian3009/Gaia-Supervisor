"""lora_ready.py — V131 readiness fine-tuning LoRA (offline-first).

Le fine-tuning LoRA (unsloth/torch) nécessite GPU + VRAM suffisante. Ce module
ne télécharge RIEN : il vérifie la disponibilité réelle (torch, CUDA, VRAM via
nvidia-smi) et retourne un verdict + le chemin documenté si non-dispo.

Verdicts :
  - 'ready'       : torch+CUDA présents, VRAM >= requis -> on peut lancer LoRA
  - 'no_torch'    : torch absent (installation requise, hors scope offline)
  - 'no_gpu'      : torch présent mais CUDA/GPU indisponible
  - 'low_vram'    : VRAM insuffisante pour le modèle cible (min 8 Go)
  - 'unknown'     : pas d'info (nvidia-smi absent)

Trust=0 : aucune écriture, aucune exécution de code distant. Vérifications
locales uniquement. Aucun chemin en dur.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from typing import Dict, Any

_MIN_VRAM_GB = 8.0


def _torch_info() -> Dict[str, Any]:
    try:
        import torch
        return {
            "present": True,
            "version": getattr(torch, "__version__", "?"),
            "cuda_available": bool(torch.cuda.is_available()),
            "device_count": int(torch.cuda.device_count()) if torch.cuda.is_available() else 0,
            "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "",
        }
    except Exception:
        return {"present": False}


def _vram_gb() -> float:
    """VRAM totale (Go) via nvidia-smi si présent, sinon 0."""
    if shutil.which("nvidia-smi") is None:
        return 0.0
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, encoding="utf-8", errors="replace", text=True, timeout=10,
        )
        val = r.stdout.strip().splitlines()[0] if r.stdout.strip() else "0"
        return float(val) / 1024.0
    except Exception:
        return 0.0


def readiness(min_vram_gb: float = _MIN_VRAM_GB) -> Dict[str, Any]:
    """Verdict LoRA readiness local (aucun téléchargement)."""
    torch_ = _torch_info()
    vram = _vram_gb()
    cuda_ok = bool(torch_.get("cuda_available", False))
    if not torch_.get("present", False):
        verdict = "no_torch"
        detail = "torch absent — installer torch+CUDA (hors scope offline, GPU requis)"
    elif not cuda_ok:
        verdict = "no_gpu"
        detail = "torch présent mais CUDA indisponible (CPU-only?)"
    elif vram > 0 and vram < min_vram_gb:
        verdict = "low_vram"
        detail = f"VRAM {vram:.1f} Go < min {min_vram_gb:.0f} Go requis"
    elif vram > 0:
        verdict = "ready"
        detail = f"GPU {torch_['device_name']} ({vram:.1f} Go) OK — LoRA possible"
    else:
        verdict = "unknown"
        detail = "nvidia-smi absent — GPU non vérifiable (assume prudence)"
    return {
        "verdict": verdict,
        "detail": detail,
        "torch": torch_.get("version") if torch_.get("present") else None,
        "cuda_available": cuda_ok,
        "vram_gb": round(vram, 1) if vram else None,
        "min_vram_gb": min_vram_gb,
        "recommended_path": {
            "ready": "lancer un train LoRA (unsloth) sur le nœud Puissance",
            "no_torch": "installer torch+CUDA puis relancer readiness()",
            "no_gpu": "fine-tuning impossible sur CPU — utiliser le routage V130",
            "low_vram": "réduire la taille du modèle cible ou quantifier (model_distill)",
            "unknown": "vérifier manuellement la VRAM (nvidia-smi)",
        }.get(verdict, ""),
    }


def status() -> Dict[str, Any]:
    return {
        "module": "lora_ready.py",
        "min_vram_gb": _MIN_VRAM_GB,
        "readiness": readiness(),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2))
