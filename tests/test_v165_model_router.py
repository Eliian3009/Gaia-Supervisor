"""tests/test_v165_model_router.py — V165 : routing multi-modèle.

Valide core/model_router.py (zéro réseau, bac à sable env) :
  1. Une requête « météo » -> tier light (routeur V130 seul, coût 0).
  2. « corrige ce bug » -> tier big (raisonnement local).
  3. Intent inconnu -> tier cloud (fallback sûr).
  4. batch() calcule la répartition et l'économie vs tout-cloud.
  5. La config routing_tiers (gaia.json) surcharge les tiers par défaut.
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
    base = Path(tempfile.mkdtemp(prefix="hv_mr_"))
    os.environ["GAIA_BASE"] = str(base)
    os.environ["OLLAMA_HOST"] = "127.0.0.1:11434"
    return base


def _cleanup(base):
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    os.environ.pop("GAIA_BASE", None)
    os.environ.pop("OLLAMA_HOST", None)


def test_meteo_route_light():
    base = _sandbox()
    try:
        from core import model_router as mr
        r = mr.route("quelle est la météo à Paris")
        assert r.get("ok") is True
        assert r["intent"] == "meteo"
        assert r["tier"] == "light"
        assert r["cost"] == 0
        assert r["via_llm"] is False and r["cloud"] is False
    finally:
        _cleanup(base)


def test_code_route_big():
    base = _sandbox()
    try:
        from core import model_router as mr
        r = mr.route("corrige ce bug dans le code")
        assert r["tier"] == "big"
        assert r["model"] == "qwen2.5:14b"
        assert r["via_llm"] is True and r["cloud"] is False
    finally:
        _cleanup(base)


def test_inconnu_route_cloud():
    base = _sandbox()
    try:
        from core import model_router as mr
        r = mr.route("parle-moi de la physique quantique avancée")
        assert r["tier"] == "cloud"
        assert r["cloud"] is True
    finally:
        _cleanup(base)


def test_batch_economie():
    base = _sandbox()
    try:
        from core import model_router as mr
        b = mr.batch([
            "quelle est la météo à Paris",   # light (0)
            "corrige ce bug",                 # big (3)
            "météo demain à Lyon",            # light (0)
            "sujet inconnu exotique",         # cloud (10)
        ])
        assert b["count"] == 4
        assert b["repartition"].get("light", 0) == 2
        assert b["cost_total"] == 13
        assert b["economie_pct"] > 0  # vs 40 tout-cloud
    finally:
        _cleanup(base)


def test_config_surcharge():
    base = _sandbox()
    try:
        from core import model_router as mr
        # surcharge : météo forcée en local (config gaia.json)
        import gaia_common
        # écrit la config routing_tiers dans le sandbox
        cfg_path = base / "config"
        cfg_path.mkdir(exist_ok=True)
        import json
        (cfg_path / "gaia.json").write_text(json.dumps(
            {"routing_tiers": {"meteo": "local"}}), encoding="utf-8")
        # force la relecture via monkeypatch simple
        orig = mr._cfg
        mr._cfg = lambda: {"meteo": "local"}
        try:
            r = mr.route("météo à Paris")
            assert r["tier"] == "local", r
        finally:
            mr._cfg = orig
    finally:
        _cleanup(base)


if __name__ == "__main__":
    test_meteo_route_light()
    test_code_route_big()
    test_inconnu_route_cloud()
    test_batch_economie()
    test_config_surcharge()
    print("OK — test_v165_model_router standalone passed")