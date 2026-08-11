"""core/trust_guard.py — V177 : garde-fous Trust.

Couche de garde-fous CENTRALE appliquée à toutes les actions sensibles
(exécution de code, écriture disque, réseau, plugins). Chaque action passe
par un niveau de confiance (Trust) et une politique : refuse, demande, autorise.

  - check(action, context)   : évalue si une action est autorisée
  - level(action)            : niveau Trust requis pour une action
  - policy(action, policy)   : définit la politique (deny/ask/allow)
  - audit(action, ok, reason): log l'événement (pour V157 / traçabilité)

Niveaux Trust (de faible à élevé) :
  0 = lecture seule locale (sûr)
  1 = écriture locale non critique (mémoire, config user)
  2 = exécution de code sandboxé (plugins V143, Ollama)
  3 = exécution système / réseau sortant / mutation globale

Politiques par défaut (Trust=0 — tout est restrictif par défaut) :
  - Niveau 3 (réseau sortant, wipe) -> deny sauf allowlist explicite
  - Niveau 2 (plugins)               -> ask (validation checksum V143)
  - Niveau 1                         -> allow (dans le profil user)
  - Niveau 0                         -> allow
"""
from __future__ import annotations

import threading
from typing import Any, Dict, Optional

# Niveaux Trust par type d'action
_LEVELS: Dict[str, int] = {
    "memory:read": 0,
    "status:read": 0,
    "memory:write": 1,
    "config:write": 1,
    "plugin:run": 2,
    "ollama:chat": 2,
    "webhook:emit": 2,
    "network:out": 3,
    "system:wipe": 3,
    "fs:write_global": 3,
    "exec:shell": 3,
}

# Politiques par défaut (deny par défaut pour les niveaux élevés)
_DEFAULT_POLICY: Dict[int, str] = {
    0: "allow",
    1: "allow",
    2: "ask",
    3: "deny",
}

_lock = threading.RLock()
_POLICY: Dict[int, str] = dict(_DEFAULT_POLICY)
_AUDIT: list = []


def level(action: str) -> int:
    return _LEVELS.get(action, 3)


def policy(action: Optional[int], policy: str) -> Dict[str, Any]:
    """Définit la politique pour un niveau (0-3) : deny/ask/allow."""
    if action is None or not (0 <= int(action) <= 3):
        return {"ok": False, "error": "niveau invalide (0-3)"}
    if policy not in ("deny", "ask", "allow"):
        return {"ok": False, "error": "politique invalide (deny/ask/allow)"}
    with _lock:
        _POLICY[int(action)] = policy
    return {"ok": True, "level": int(action), "policy": policy}


def check(action: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Évalue si une action est autorisée.

    Retourne {ok, action, level, policy, decision: allow|ask|deny, reason}.
    """
    context = context or {}
    lvl = level(action)
    with _lock:
        pol = _POLICY.get(lvl, "deny")
    # allowlist : action explicitement autorisée par le contexte (ex: réseau
    # vers un hôte de confiance V145/V146)
    allow = context.get("allow", False)
    if pol == "allow" or (pol == "deny" and allow):
        decision = "allow"
        reason = "politique allow" if pol == "allow" else "allowlist explicite"
    elif pol == "ask":
        decision = "ask"
        reason = "validation requise (checksum/approbation)"
    else:  # deny
        decision = "deny"
        reason = f"niveau {lvl} refusé par défaut (Trust=0)"
    return {"ok": True, "action": action, "level": lvl,
            "policy": pol, "decision": decision, "reason": reason}


def audit(action: str, ok: bool, reason: str = "") -> Dict[str, Any]:
    """Enregistre un événement de garde-fou (pour traçabilité V157)."""
    with _lock:
        _AUDIT.append({"action": action, "ok": ok, "reason": reason})
        if len(_AUDIT) > 500:
            _AUDIT[:] = _AUDIT[-500:]
    return {"ok": True, "count": len(_AUDIT)}


def report() -> Dict[str, Any]:
    with _lock:
        return {"ok": True, "policy": dict(_POLICY), "levels": _LEVELS,
                "audit_size": len(_AUDIT)}


if __name__ == "__main__":
    import json
    print(json.dumps(report(), indent=2, ensure_ascii=False, default=str))
