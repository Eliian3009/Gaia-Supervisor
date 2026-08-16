from __future__ import annotations
import os
from typing import Any, Dict, List, Optional

"""module_v309.py — Orchestration IA Avancée - Routing multi-modèles (v309).
Domaine : orchestration_ia.
Fonctions : select_model, route_resources, optimize_placement
"""

def select_model(intent: str, available: list, context=None) -> str:
    if not available:
        return "default"
    keywords = intent.lower()
    if "code" in keywords or "script" in keywords:
        for m in available:
            if "code" in m.lower():
                return m
    if "reason" in keywords or "analyse" in keywords:
        for m in available:
            if "reason" in m.lower():
                return m
    return available[0]

def route_resources(request: dict, pool: dict) -> dict:
    compute = request.get("compute", 1.0)
    gpu = request.get("gpu", False)
    memory = request.get("memory", 4.0)
    result = {"compute": compute, "gpu": gpu, "memory": memory, "status": "ok"}
    if gpu and not pool.get("gpu_available", False):
        result["gpu"] = False
        result["fallback"] = "cpu_only"
    if memory > pool.get("max_memory", 16.0):
        result["status"] = "memory_limit_exceeded"
    return result

def optimize_placement(modules: list, constraints: dict) -> list:
    result = []
    for mod in modules:
        copy = mod.copy()
        mem_req = copy.get("needs_memory", 4.0)
        mem_limit = constraints.get("memory_limit", 16.0)
        if mem_req <= mem_limit and copy.get("needs_gpu", False):
            if constraints.get("gpu_available", False):
                copy["placement"] = "gpu_optimized"
            else:
                copy["placement"] = "cpu_reduced"
        else:
            copy["placement"] = "cpu_minimal"
        result.append(copy)
    return result

def main():
    print("module_v309 - orchestration_ia")
    print("Fonctions: select_model, route_resources, optimize_placement")

if __name__ == "__main__":
    main()
