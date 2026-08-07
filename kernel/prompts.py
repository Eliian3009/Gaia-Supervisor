"""
kernel/prompts.py — Auto-amélioration des prompts contractuels (Volume 18).

Prompts versionnés + contrat de sortie + amélioration par A/B mesuré :
- PromptContract : {name, version, system, schema_attendu, notes}.
- Enregistrement des échecs → proposition d'amélioration.
- A/B : comparer deux versions sur une métrique, garder la meilleure.
- Validation humaine obligatoire avant activation (Trust=0 : pas d'auto-remplacement).

NORME : les prompts sont du texte ; aucun chemin/port/IP en dur.

Usage :
    c = PromptContract(name="gen3d", version=1, system="...", schema="...")
    register_contract(c)
    record_failure("gen3d", "spec invalide")
    suggest_improvement("gen3d")     # -> proposition texte
    ab_test("gen3d", v1, v2, scorer)  # -> {winner, scores}
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

try:
    from .eventbus import make_message
except ImportError:
    from eventbus import make_message


@dataclass
class PromptContract:
    """Contrat de prompt : versionné, avec schéma de sortie attendu."""
    name: str
    version: int = 1
    system: str = ""
    schema: str = ""            # description du format attendu (ex: "JSON {shape, size}")
    notes: str = ""
    created: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {"name": self.name, "version": self.version, "system": self.system,
                "schema": self.schema, "notes": self.notes, "created": self.created}


_REGISTRY: Dict[str, PromptContract] = {}
_FAILURES: Dict[str, List[dict]] = {}   # name -> [{ts, error, context}]


def register_contract(contract: PromptContract) -> None:
    """Enregistre (ou met à jour) un contrat de prompt."""
    _REGISTRY[contract.name] = contract


def get_contract(name: str) -> Optional[PromptContract]:
    return _REGISTRY.get(name)


def record_failure(name: str, error: str, context: str = "") -> None:
    """Enregistre un échec d'exécution pour un prompt (base de l'amélioration)."""
    _FAILURES.setdefault(name, []).append({"ts": time.time(), "error": error,
                                           "context": context[:200]})
    # borne la mémoire des échecs
    if len(_FAILURES[name]) > 100:
        _FAILURES[name] = _FAILURES[name][-100:]


def failure_stats(name: str) -> dict:
    """Statistiques d'échecs pour un prompt (dernière heure / total)."""
    now = time.time()
    all_f = _FAILURES.get(name, [])
    last_hour = [f for f in all_f if now - f["ts"] < 3600]
    return {"total": len(all_f), "last_hour": len(last_hour)}


def suggest_improvement(name: str) -> str:
    """Analyse les échecs et propose une amélioration de prompt (texte).

    Retourne une proposition à VALIDER par l'humain (Trust=0) — jamais
    appliquée automatiquement.
    """
    stats = failure_stats(name)
    if stats["total"] == 0:
        return f"[{name}] aucun échec enregistré — pas d'amélioration nécessaire."
    contract = get_contract(name)
    base = f"[{name}] {stats['total']} échecs (dont {stats['last_hour']} dernière heure)."
    if contract:
        base += f" Contrat v{contract.version}: schema='{contract.schema[:60]}'."
    # analyse simple des erreurs récurrentes (préfixe d'erreur)
    counts: Dict[str, int] = {}
    for f in _FAILURES.get(name, []):
        prefix = f["error"][:40]
        counts[prefix] = counts.get(prefix, 0) + 1
    top = sorted(counts.items(), key=lambda kv: -kv[1])[:3]
    if top:
        base += " Erreurs fréquentes: " + "; ".join(f"'{e}' x{n}" for e, n in top)
    base += " → Proposition: préciser le contrat (schéma, exemples) et re-tester en A/B."
    return base


def ab_test(name: str, version_a: PromptContract, version_b: PromptContract,
            scorer: Callable[[PromptContract], float],
            min_delta: float = 0.05) -> dict:
    """Compare deux versions d'un prompt sur une métrique (scorer → 0..1).

    Retourne {winner, scores, delta, decision}. N'active RIEN (Trust=0).
    """
    sa = scorer(version_a)
    sb = scorer(version_b)
    delta = sb - sa
    if delta >= min_delta:
        winner = "B"
    elif delta <= -min_delta:
        winner = "A"
    else:
        winner = "egalite"
    return {"winner": winner, "scores": {"A": round(sa, 3), "B": round(sb, 3)},
            "delta": round(delta, 3), "min_delta": min_delta,
            "decision": "activer_B" if winner == "B" else "garder_A",
            "validation_humaine": "requise"}
