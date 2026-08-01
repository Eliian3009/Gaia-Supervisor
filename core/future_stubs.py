"""M23/M24/M25 - Stubs DEFENSIFS LOCAL (Gaia-Supervisor).

Ces capabilities sont planifiees mais NON implementees (pas de reseau externe,
pas de cloud). Elles exposent une API homogene (info/disabled) pour que
l'UI et le supervisor puissent les lister sans crasher. Aucune donnee externe.

  M23 Sync multi-postes     : conflict-free merge offline (non fait)
  M24 Mobile               : companion app (non fait)
  M25 Meta-apprentissage   : revision auto des regles (non fait)

Trust=0 : aucune eval/exec/shell, aucun appel reseau.
"""
from typing import Any, Dict, Optional
import copy

STUBS: Dict[str, Dict[str, Any]] = {
    "M23": {
        "nom": "Sync multi-postes",
        "etat": "stub",
        "offline_only": True,
        "description": "Synchronisation d'etat entre plusieurs postes Gaia "
                       "via merge conflict-free (CRDT/JSONL). Non implemente.",
        "bloquant": "pas de transport reseau local securise entre postes",
    },
    "M24": {
        "nom": "Mobile",
        "etat": "stub",
        "offline_only": True,
        "description": "Companion app mobile (notif/commandes). Non implemente.",
        "bloquant": "pas de serveur push local + app client",
    },
    "M25": {
        "nom": "Meta-apprentissage",
        "etat": "stub",
        "offline_only": True,
        "description": "Revision automatique des regles/ponderations selon "
                       "les retours (M18). Non implemente.",
        "bloquant": "pas de moteur d'inference locale pour re-ponderer",
    },
}

def info() -> Dict[str, Any]:
    """Retourne les metadonnees du module de stubs."""
    return {"module": "M23-25", "offline": True, "stubs": copy.deepcopy(STUBS)}

def status(key: Optional[str] = None) -> Dict[str, Any]:
    """Retourne le statut d'un stub specifique ou de tous les stubs."""
    if key is not None:
        stub = STUBS.get(key)
        if stub is None:
            return {"error": "inconnu"}
        return copy.deepcopy(stub)
    return copy.deepcopy(STUBS)