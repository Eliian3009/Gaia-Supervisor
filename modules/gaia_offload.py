"""gaia_offload.py — Offload sélectif d'inférence (V111, Edge Farm).

Route une tâche LLM vers le bon nœud selon sa complexité + disponibilité,
en s'appuyant sur le **NodeRegistry dynamique (V110)** — plus AUCune IP en dur
(tout vient de gc.cfg via le registry, qui connait 10.0.0.1/10.0.0.2 RJ45).

Stratégie :
  - tâche 'lourde'  -> nœud compute (Puissance, Ollama) si en ligne, sinon head
  - tâche 'simple'  -> nœud head (Mini-PC, léger) si en ligne, sinon compute
  - 'auto'          -> compute d'abord (capacité Ollama), fallback head

Offline-first, Trust=0. Dégrade en silence si un backend tombe.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

# bootstrap sys.path (norme gaia_common)
ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "core"), str(ROOT / "modules"), str(ROOT / "kernel")):
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from kernel.node import get_node_registry, NodeRole, NodeState
except Exception:  # pragma: no cover — module testable seul
    get_node_registry = None
    NodeRole = NodeState = None


# Tâches simples -> Mini-PC (head, modèle léger) ; tâches lourdes -> Puissance (compute)
SIMPLE = {"chat", "rappel", "triage", "classification", "nom", "extraction", "wake"}
LOURD = {"resume", "analyse", "code", "coherence", "redaction", "raisonnement", "vision"}


def _ollama_nodes():
    """Retourne (compute_nodes, head_nodes) en ligne possédant Ollama."""
    if get_node_registry is None:
        return [], []
    reg = get_node_registry()
    online = reg.online()
    cap = reg.dispatch_by_capability  # non utilisé directement (on filtre rôle)
    compute = [n for n in online if n.role == NodeRole.COMPUTE and n.capabilities.ollama]
    head = [n for n in online if n.role == NodeRole.HEAD and n.capabilities.ollama]
    return compute, head


def select_backend(task: str = "chat", complexity: str = "auto") -> Optional[str]:
    """Retourne l'URL Ollama du nœud choisi, ou None si aucun Ollama en ligne.

    complexity: 'simple' | 'lourd' | 'auto'.
    """
    t = (task or "").lower()
    compute, head = _ollama_nodes()

    if complexity == "lourd" or any(k in t for k in LOURD):
        # gros modèle sur compute (Puissance) si dispo
        if compute:
            return _ollama_url(compute[0].ip)
        if head:
            return _ollama_url(head[0].ip)
        return None

    if complexity == "simple" or any(k in t for k in SIMPLE):
        # tâche simple sur head (Mini-PC) si dispo, sinon compute
        if head:
            return _ollama_url(head[0].ip)
        if compute:
            return _ollama_url(compute[0].ip)
        return None

    # auto : compute d'abord (capacité Ollama), fallback head
    if compute:
        return _ollama_url(compute[0].ip)
    if head:
        return _ollama_url(head[0].ip)
    return None


def _ollama_url(ip: str) -> str:
    port = int((gc.cfg("ollama_port", 11434) if gc else 11434))
    return f"http://{ip}:{port}"


def status() -> dict:
    """État des backends Ollama découverts via le registry (NORME)."""
    compute, head = _ollama_nodes()
    current = select_backend()
    base = {
        "compute_up": bool(compute),
        "head_up": bool(head),
        "current": current,
    }
    if gc is not None and hasattr(gc, "ok"):
        return gc.ok(**base)
    return base


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2))
