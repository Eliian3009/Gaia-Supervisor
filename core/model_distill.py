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


# ── V130 : routage d'intents par modèle léger (petit modèle de routage) ─────
# Tables locales offline (éditables) : type de tâche -> device / modèle.
_TASK_DEVICE = {
    "wake": "edge", "triage": "edge", "nom": "edge", "classification": "edge",
    "chat": "mini_pc", "rappel": "mini_pc", "extraction": "mini_pc",
    "resume": "puissant", "analyse": "puissant", "code": "puissant",
    "raisonnement": "puissant", "vision": "puissant",
}
# Sous-ensemble de tâches routables par le modèle LE PLUS LÉGER (edge)
_LIGHT_ROUTABLE = {"wake", "triage", "nom", "classification"}


def select_route(task: str = "chat", device: str = "") -> Dict[str, Any]:
    """V130 : route une tâche vers le modèle le plus léger adapté.

    Retourne {task, device, model, quant, ollama_url, via_offload}.
    - task -> device via _TASK_DEVICE (tâches simples -> edge/mini_pc, lourdes
      -> puissant) ; `device` explicite prend le dessus.
    - model = 1er choix de la table device (recommand()).
    - quant recommandée par device (q4_K_M pour edge/mini_pc, q8_0 puissant).
    - ollama_url via l'offload V111 si dispo (routage cluster réel).

    C'est la fondation d'un "petit modèle de routage" : sans training, on
    choisit le modèle le plus léger qui couvre la tâche (économie RAM/VRAM).
    """
    t = (task or "chat").lower()
    dev = (device or _TASK_DEVICE.get(t, "mini_pc")).lower()
    rec = recommend(dev, t)
    quant = "q4_K_M" if dev in ("edge", "mini_pc") else "q8_0"
    # offload V111 (cluster réel) si dispo
    url = ""
    via = False
    try:
        from modules.gaia_offload import select_backend
        complexity = "simple" if dev in ("edge", "mini_pc") else "lourd"
        url = select_backend(task=t, complexity=complexity) or ""
        via = bool(url)
    except Exception:
        pass
    return {
        "task": t,
        "device": dev,
        "model": rec["recommended"],
        "quant": quant,
        "light_routable": t in _LIGHT_ROUTABLE,
        "ollama_url": url,
        "via_offload": via,
    }


def light_route_tasks() -> List[str]:
    """Tâches routables par le modèle le plus léger (edge)."""
    return sorted(_LIGHT_ROUTABLE)


if __name__ == "__main__":
    print(recommend("edge"))
    print(quant_estimate(30, "q4_K_M"))
    print("status:", status())
