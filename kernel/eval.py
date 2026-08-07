"""
kernel/eval.py — Évaluation croisée multi-points de vue (Volume 17).

Pattern Juge / Avocat / Évaluateur :
- Juge : applique une grille stricte (exactitude, robustesse, conformité, perf).
- Avocat : défend la production (cherche les points forts, atténue les faiblesses).
- Évaluateur : tranche avec un score composite + recommandation.

NORME : zéro dépendance externe ; les fonctions de scoring sont pures
(entrée dict, sortie dict), testables sans LLM.

Usage :
    result = evaluate(criteria={"exactitude": 4, "robustesse": 3}, threshold=3.0)
    result["score"]      # composite
    result["decision"]   # "valider" | "retravailler"
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

try:
    from .eventbus import make_message
except ImportError:
    from eventbus import make_message

# Grille par défaut (notes 0-5)
DEFAULT_CRITERIA = {
    "exactitude": "Le résultat répond-il exactement à l'objectif ?",
    "robustesse": "Résiste-t-il aux cas limites / entrées invalides ?",
    "conformite": "Respecte-t-il les normes du projet (chemins, utf-8, Trust=0) ?",
    "performance": "Le coût / la latence sont-ils raisonnables ?",
}

# Seuil par défaut de la recommandation (0-5)
DEFAULT_THRESHOLD = 3.0


def judge(criteria_scores: Dict[str, float], weights: Optional[Dict[str, float]] = None) -> dict:
    """Le Juge : score pondéré + critiques. Retourne {notes, moyenne, critiques}."""
    weights = weights or {k: 1.0 for k in criteria_scores}
    total_w = sum(weights.get(k, 1.0) for k in criteria_scores) or 1.0
    weighted = sum(criteria_scores.get(k, 0.0) * weights.get(k, 1.0) for k in criteria_scores)
    moyenne = weighted / total_w
    critiques = [f"{k}={v}" for k, v in sorted(criteria_scores.items())
                 if v < DEFAULT_THRESHOLD]
    return {"notes": dict(criteria_scores), "moyenne": round(moyenne, 2), "critiques": critiques}


def advocate(production: Dict[str, Any], criteria_scores: Dict[str, float]) -> dict:
    """L'Avocat : plaide pour la production (points forts + atténuations)."""
    forts = [k for k, v in criteria_scores.items() if v >= DEFAULT_THRESHOLD]
    faibles = [k for k, v in criteria_scores.items() if v < DEFAULT_THRESHOLD]
    return {
        "points_forts": forts,
        "attenuations": [f"{k} peut être amélioré sans blocage" for k in faibles],
        "plaidoirie": "production défendable" if len(forts) >= len(faibles) else "production fragile",
    }


def evaluate(criteria_scores: Dict[str, float],
             weights: Optional[Dict[str, float]] = None,
             threshold: float = DEFAULT_THRESHOLD,
             production: Optional[Dict[str, Any]] = None) -> dict:
    """Évaluation croisée complète : Juge + Avocat + Évaluateur.

    Retourne {score, decision, juge, avocat, ts}.
    decision = "valider" si score >= threshold, sinon "retravailler".
    """
    j = judge(criteria_scores, weights)
    av = advocate(production or {}, criteria_scores)
    score = j["moyenne"]
    decision = "valider" if score >= threshold else "retravailler"
    return {
        "score": score,
        "decision": decision,
        "threshold": threshold,
        "juge": j,
        "avocat": av,
        "ts": time.time(),
    }


def loop_until_threshold(run_production, criteria_of, max_iterations: int = 5,
                         threshold: float = DEFAULT_THRESHOLD) -> dict:
    """Boucle évaluation → retravail jusqu'au seuil (budget borné).

    run_production() -> production ; criteria_of(production) -> {critere: note}.
    Retourne {ok, iterations, evaluations}.
    """
    history = []
    for i in range(1, max_iterations + 1):
        prod = run_production()
        scores = criteria_of(prod)
        ev = evaluate(scores, threshold=threshold, production=prod)
        ev["iteration"] = i
        history.append(ev)
        if ev["decision"] == "valider":
            return {"ok": True, "iterations": i, "evaluations": history}
    return {"ok": False, "iterations": max_iterations,
            "evaluations": history, "reason": "budget d'itérations épuisé"}
