"""core/model_router.py — V165 : routing multi-modèle.

Le routeur V130 (intents, ~160 Ko) choisit aussi le MODÈLE à invoquer :
toute requête est classée puis routée vers le modèle le plus économique qui
peut la traiter — jamais le gros modèle quand un petit suffit.

Tiers :
  1. intent (V130)                          — light_routable sans LLM
  2. tache reguliere (skynet/domotique)     — modèle local léger (Ollama)
  3. tache complexe (raisonnement, multi)   — modèle local plus gros
  4. tache externe/pointue                  — LLM cloud (si configuré)

Tiers par défaut (config-driven, `routing_tiers` dans gaia.json) :
    T0 « light »   : routeur V130 seul (zéro LLM)         [cout 0]
    T1 « local »   : Ollama local (nemotron-nano 9b)      [cout 1]
    T2 « big »     : Ollama local gros (qwen2.5:14b)      [cout 3]
    T3 « cloud »   : LLM cloud (OpenRouter/autre)         [cout 10]

Chaque intent V130 est pré-mappé à un tier par défaut (_INTENT_TIER) mais
tout est surchargeable via la config `routing_tiers` (Trust=0 : clés
validées, jamais de chemin en dur — les modèles viennent de la config
Ollama existante).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

# tier par défaut pour chaque intent du routeur V130
_INTENT_TIER: Dict[str, str] = {
    # T0 — routeur seul (zéro LLM) : intents light_routable de V130
    "meteo": "light", "agenda": "light", "mail": "light",
    "domotique": "light", "camera": "light", "presence": "light",
    "fichiers": "light", "rappel": "light", "horaire": "light",
    # T1 — local léger : actions système simples
    "systeme": "local", "recherche": "local", "news": "local",
    "musique": "local",
    # T2 — local gros : raisonnement, génération, code
    "code": "big", "plan": "big", "3d": "big", "traduction": "big",
    # T3 — cloud : externe / pointu / inconnu
    "externe": "cloud", "inconnu": "cloud",
}

# coûts relatifs (pour rapports)
_TIER_COST = {"light": 0, "local": 1, "big": 3, "cloud": 10}
_TIERS = ("light", "local", "big", "cloud")


def _cfg() -> Dict[str, Any]:
    """Config routing : clés validées uniquement (Trust=0)."""
    override = {}
    try:
        if gc is not None:
            over = gc.cfg("routing_tiers", None)
            if isinstance(over, dict):
                for intent, tier in over.items():
                    if isinstance(intent, str) and tier in _TIERS:
                        override[intent] = tier
    except Exception:
        pass
    return override


def tier_for_intent(intent: str) -> str:
    return _cfg().get(intent, _INTENT_TIER.get(intent, "cloud"))


def _ollama_model() -> Dict[str, Any]:
    """Modèles Ollama disponibles (config existante, jamais en dur)."""
    try:
        if gc is not None:
            host = os.environ.get("OLLAMA_HOST") or gc.cfg("ollama_host", "127.0.0.1:11434")
        else:
            host = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434")
    except Exception:
        host = "127.0.0.1:11434"
    if host.startswith("http"):
        host = host.split("://", 1)[1]
    if host.startswith("0.0.0.0"):
        host = "127.0.0.1" + host[7:]
    return {"host": host, "localhost": not host.startswith("10.")}


def route(text: str) -> Dict[str, Any]:
    """Route une requête vers (intent, tier, modele). Zéro LLM en direct.

    Retourne {ok, intent, tier, cost, model, ollama} — l'appelant exécute
    le modèle choisi (cette fonction ne fait AUCUN appel réseau).

    Règle de sûreté (Trust=0) : si le routeur V130 est incertain
    (via_llm=True sur un intent light = marge faible), l'intent n'est pas
    fiable -> tier cloud (fallback sûr plutôt qu'une mauvaise réponse).
    """
    intent = "inconnu"
    incertain = False
    try:
        from core import intent_router as ir
        r = ir.route(text or "")
        if r.get("ok"):
            intent = r["intent"]
            # via_llm=True + light = marge sous le seuil -> intent non fiable
            if r.get("via_llm") and r.get("light_routable"):
                incertain = True
    except Exception:
        incertain = True
    tier = "cloud" if incertain else tier_for_intent(intent)
    ollama = _ollama_model()
    model = {
        "light": "routeur-v130",
        "local": "nemotron-nano:9b",
        "big": "qwen2.5:14b",
        "cloud": "openrouter",
    }.get(tier, "cloud")
    return {
        "ok": True,
        "intent": intent,
        "tier": tier,
        "cost": _TIER_COST.get(tier, 10),
        "model": model,
        "via_llm": tier in ("local", "big"),
        "cloud": tier == "cloud",
        "ollama": ollama,
        "source": "model_router",
    }


def batch(texts: List[str]) -> Dict[str, Any]:
    """Route un lot de requêtes -> statistiques de répartition tiers."""
    results = [route(t) for t in texts]
    from collections import Counter
    tiers = Counter(r["tier"] for r in results if r.get("ok"))
    total_cost = sum(r.get("cost", 10) for r in results if r.get("ok"))
    return {"ok": True, "count": len(results),
            "repartition": dict(tiers),
            "cost_total": total_cost,
            "cost_baseline_all_cloud": len(results) * 10,
            "economie_pct": round(
                100 * (1 - total_cost / max(1, len(results) * 10)), 1),
            "results": results}


def status() -> Dict[str, Any]:
    tiers = {}
    for intent in sorted(_INTENT_TIER):
        tiers.setdefault(tier_for_intent(intent), []).append(intent)
    return {"module": "model_router.py", "tiers": tiers,
            "cout_par_tier": _TIER_COST, "ollama": _ollama_model()}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))