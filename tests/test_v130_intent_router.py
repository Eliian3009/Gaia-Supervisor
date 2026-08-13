"""tests/test_v130_intent_router.py — V130 : distillation du routage d'intents.

Valide core/intent_router.py : petit modèle entraîné (TF-IDF + LinearSVC,
~160 Ko) qui route >= 90 % des requêtes SANS appeler le LLM 9B, avec une
précision >= 90 % sur les routages confiants. Critère V130 réel.

Sans réseau, sans Ollama : le modèle s'entraîne sur le dataset embarqué (~2 s).

Usage :
    python tests/test_v130_intent_router.py
    python -m pytest tests/test_v130_intent_router.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _get_router():
    from core import intent_router as ir
    return ir


def test_modele_se_entraine_et_route_sans_llm():
    """Le modèle s'entraîne, route les requêtes et économise le LLM."""
    ir = _get_router()
    r = ir.IntentRouter()
    rep = r.train()
    assert rep.get("ok") is True
    assert rep["intents"] >= 10
    assert rep["samples"] >= 200

    # requêtes typiques routées SANS LLM (marge >= seuil, light_routable)
    for q in ["quelle est la météo à Paris", "ajoute un rendez-vous demain",
              "allume la lumière du salon", "que voit la caméra",
              "génère un objet 3d", "qui est à la maison"]:
        res = r.route(q)
        assert res.get("ok") is True, q
        assert res["via_llm"] is False, f"{q} -> {res}"


def test_intents_lourds_passent_au_llm():
    """Tâches lourdes (code, raisonnement) non routées par le modèle léger."""
    ir = _get_router()
    r = ir.IntentRouter()
    r.train()
    res = r.route("corrige ce bug")
    assert res.get("intent") == "code"
    assert res["via_llm"] is True  # pas dans light_routable


def test_critere_v130_90_pct_sans_llm():
    """Critère V130 : >= 90 % des requêtes routées SANS LLM, précision >= 90 %."""
    ir = _get_router()
    ev = ir.evaluate()
    assert ev.get("ok") is True, ev
    assert ev["routage_sans_llm"] >= 0.90, f"routage={ev['routage_sans_llm']}"
    assert ev["precision_routage"] >= 0.90, f"precision={ev['precision_routage']}"
    assert ev.get("critere_v130") is True, ev


def test_modele_persiste_et_charge():
    """Le modèle est sauvegardé (< 2 MB) et rechargeable."""
    import tempfile
    from pathlib import Path as P

    ir = _get_router()
    r = ir.IntentRouter()
    r.train()
    with tempfile.TemporaryDirectory() as td:
        path = P(td) / "router.pkl"
        r.save(path)
        assert path.is_file()
        assert path.stat().st_size < 2 * 1024 * 1024, "modèle > 2 MB"
        r2 = ir.IntentRouter()
        assert r2.load(path) is True
        res = r2.route("météo du jour")
        assert res["intent"] == "meteo"


if __name__ == "__main__":
    test_modele_se_entraine_et_route_sans_llm()
    test_intents_lourds_passent_au_llm()
    test_critere_v130_90_pct_sans_llm()
    test_modele_persiste_et_charge()
    print("OK — test_v130_intent_router standalone passed")
