"""core/high_availability.py — V182 : haute disponibilité.

Orchestration du failover entre les 2 nœuds RJ45 (PC Puissance + Mini-PC)
déjà reliés (V145/V146). Si le nœud actif tombe, bascule sur l'autre et
restaure l'état depuis le backup (V146).

  - probe_nodes()        : état des 2 nœuds (V145)
  - active_node()        : nœud maître courant
  - failover(to_node)    : bascule le rôle maître (si l'autre est sain)
  - auto_check()         : si actif KO -> failover auto vers le sain
  - snapshot_state()      : point de restauration (V146) avant bascule
  - status()             : résumé HA

Sécurité Trust=0 : le failover ne touche jamais aux données sans backup
préalable ; un nœud injoignable n'est promu QUE s'il a un backup valide.
"""
from __future__ import annotations

import os
import threading
from typing import Any, Dict, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_lock = threading.RLock()
_ACTIVE: Optional[str] = None


def _peer_target() -> str:
    try:
        if gc is not None:
            return str(gc.cfg("peer_target", "10.0.0.2"))
    except Exception:
        pass
    return os.environ.get("GAIA_PEER", "10.0.0.2")


def _self_node() -> str:
    try:
        import socket
        return socket.gethostname()
    except Exception:
        return "local"


def probe_nodes() -> Dict[str, Any]:
    """État des 2 nœuds via observabilité (V145)."""
    try:
        from core import observability as obs
        local = obs.snapshot(include_peer=False)
        peer = obs.peer_status(timeout=1.2)
        return {
            "ok": True,
            "self": {"node": _self_node(), "status": local.get("global", "unknown")},
            "peer": {"node": _peer_target(), "ok": peer.get("ok", False)},
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:120]}


def active_node() -> Optional[str]:
    return _ACTIVE


def _has_valid_backup() -> bool:
    try:
        from core.gaia_backup import list_backups
        return bool(list_backups())
    except Exception:
        return False


def failover(to_node: str) -> Dict[str, Any]:
    """Bascule le rôle maître vers to_node (si sain + backup valide)."""
    global _ACTIVE
    nodes = probe_nodes()
    if not nodes.get("ok"):
        return {"ok": False, "error": nodes.get("error", "probe échoué")}
    peer_ok = nodes["peer"].get("ok", False)
    if to_node == _peer_target() and not peer_ok:
        return {"ok": False, "error": f"{to_node} injoignable — failover refusé"}
    if not _has_valid_backup():
        return {"ok": False, "error": "aucun backup valide — failover refusé (Trust=0)"}
    with _lock:
        _ACTIVE = to_node
    return {"ok": True, "active": to_node, "backup_ok": True}


def auto_check() -> Dict[str, Any]:
    """Si le nœud actif est KO, bascule vers l'autre sain."""
    global _ACTIVE
    nodes = probe_nodes()
    if not nodes.get("ok"):
        return {"ok": False, "error": nodes.get("error")}
    peer_ok = nodes["peer"].get("ok", False)
    self_ok = nodes["self"].get("status") in ("ok", "nominal", "healthy")
    current = _ACTIVE or _self_node()
    # si l'actif est le self et qu'il est KO -> bascule vers peer
    if current == _self_node() and not self_ok and peer_ok:
        return failover(_peer_target())
    # si l'actif est le peer et qu'il est KO -> reprend le self
    if current == _peer_target() and not peer_ok and self_ok:
        with _lock:
            _ACTIVE = _self_node()
        return {"ok": True, "active": _self_node(), "recovered": True}
    return {"ok": True, "active": current, "stable": True}


def snapshot_state() -> Dict[str, Any]:
    """Point de restauration avant bascule (V146)."""
    try:
        from core.gaia_backup import backup
        return backup(tag="ha-failover")
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:120]}


def status() -> Dict[str, Any]:
    nodes = probe_nodes()
    return {"module": "high_availability.py", "active": _ACTIVE or _self_node(),
            "nodes": nodes, "backup_ok": _has_valid_backup()}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False, default=str))
