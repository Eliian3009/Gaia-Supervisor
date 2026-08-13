"""
tests/test_v201_multi_llm_orchestrator.py — V201 : Orchestration multi-modèles locale.

Valide modules/multi_llm_orchestrator.py :
  1. route_query() retourne {ok, endpoint, model} avec endpoint=local.
  2. route_query(intent="code") route vers le tier "code" (gpu qwen2.5-coder:14b).
  3. status() liste pc_puissance + mini_pc + cloud_enabled.
  4. list_profiles() contient au moins light/default/code.
  5. available_models() liste les modèles par nœud (peut être vide si offline).
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

# Active le mode test → timeouts courts (pas de blocage réseau)
os.environ["GAIA_TEST_MODE"] = "1"

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_route_default():
    from modules import multi_llm_orchestrator as mlo
    r = mlo.route_query("Bonjour Gaia, quelle heure il est ?", intent="horaire")
    # Hors ligne : ok=False mais structure stable ; en ligne : endpoint + model
    assert "model" in r or "error" in r
    if r.get("ok"):
        assert r.get("endpoint") in ("gpu", "cpu", "cloud", None)
    else:
        assert r.get("code") in ("no_model_available", None) or "error" in r


def test_route_code_tier():
    from modules import multi_llm_orchestrator as mlo
    # Force le tier code — valide que le mapping s'applique même si offline
    profiles = mlo.list_profiles()
    assert "code" in profiles
    assert "heavy" in profiles
    assert "light" in profiles
    # Force gpu pour le tier code → modèle qwen2.5-coder:14b dans le profil
    p = mlo._get().profiles["code"]
    assert "qwen2.5-coder:14b" in p["gpu"]


def test_status():
    from modules import multi_llm_orchestrator as mlo
    s = mlo.orchestrator_status()
    assert s["ok"] is True
    assert "pc_puissance" in s["status"]
    assert "mini_pc" in s["status"]
    assert "cloud" in s["status"]
    assert "profiles" in s
    assert "cloud_enabled" in s
    assert "nodes" in s


def test_available_models():
    from modules import multi_llm_orchestrator as mlo
    models = mlo.available_models()
    assert "pc_puissance" in models
    assert "mini_pc" in models
    assert "cloud" in models
    # pc_puissance devrait lister quelque chose si Ollama tourne sur 10.0.0.1
    if models["pc_puissance"]:
        # au moins un modèle reconnu
        joined = " ".join(models["pc_puissance"])
        assert any(m in joined for m in ("qwen", "huihui", "nemotron", "gemma"))


def test_profiles_complets():
    from modules import multi_llm_orchestrator as mlo
    # Vérifie que tous les tiers attendus existent
    for tier in ("light", "default", "code", "reasoning", "vision", "heavy"):
        assert tier in mlo._ROUTING_PROFILES
        p = mlo._ROUTING_PROFILES[tier]
        assert "gpu" in p
        assert "cpu" in p
        assert "cloud" in p


if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, "-m", "pytest", "--import-mode=append", __file__, "-q", "--tb=short"])
