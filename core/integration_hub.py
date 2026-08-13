"""core/integration_hub.py — V174 : intégrations tierces.

Hub d'intégrations : connecteurs déclarés (integrations_registry) + état
RÉEL de chaque intégration (testée) + cycle de vie (enable/disable).

  - list()          : intégrations + statut réel (module importable ?)
  - probe(id)       : teste une intégration (module dispo, endpoint joignable)
  - enable(id)      : active (enregistre les outils si le module expose)
  - disable(id)     : désactive
  - status()        : résumé par intégration

Trust=0 : probe() ne fait que des lectures (import + socket), enable() ne
charge un module QUE s'il est déclaré dans le registre (jamais d'import
dynamique d'un nom arbitraire).
"""
from __future__ import annotations

import importlib
import socket
import threading
from typing import Any, Dict, List, Optional

_lock = threading.RLock()
_enabled: set = set()


def _registry() -> List[Dict[str, Any]]:
    try:
        from core.integrations_registry import list_integrations
        return list_integrations().get("integrations", [])
    except Exception:
        return []


def _module_ok(module_name: str) -> bool:
    if not module_name:
        return False
    try:
        importlib.import_module(f"modules.{module_name}")
        return True
    except Exception:
        try:
            importlib.import_module(module_name)
            return True
        except Exception:
            return False


def _endpoint_ok(host: str, port: int, timeout: float = 0.8) -> bool:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        finally:
            s.close()
    except Exception:
        return False


def probe(integ_id: str) -> Dict[str, Any]:
    """Teste l'état réel d'une intégration (lecture seule)."""
    for it in _registry():
        if it.get("id") != integ_id:
            continue
        module = it.get("module", "")
        module_ok = _module_ok(module) if module else None
        endpoint = it.get("endpoint", "") or ""
        ep_ok = None
        if endpoint:
            try:
                host, _, port_s = endpoint.replace("http://", "").split("/")[0].partition(":")
                ep_ok = _endpoint_ok(host, int(port_s or 80))
            except Exception:
                ep_ok = False
        return {"ok": True, "id": integ_id, "title": it.get("title"),
                "module_ok": module_ok, "endpoint_ok": ep_ok,
                "status_declare": it.get("status"),
                "trust": it.get("trust"), "enabled": integ_id in _enabled}
    return {"ok": False, "error": f"intégration inconnue: {integ_id}"}


def list() -> Dict[str, Any]:
    out = []
    for it in _registry():
        p = probe(it.get("id"))
        out.append(p if p.get("ok") else {"id": it.get("id"),
                                          "title": it.get("title"),
                                          "error": p.get("error")})
    return {"ok": True, "integrations": out, "count": len(out)}


def enable(integ_id: str) -> Dict[str, Any]:
    """Active une intégration déclarée (charge son module si présent)."""
    for it in _registry():
        if it.get("id") != integ_id:
            continue
        module = it.get("module", "")
        if module:
            if not _module_ok(module):
                return {"ok": False, "error": f"module introuvable: {module}"}
            importlib.import_module(f"modules.{module}" if not module.startswith("modules.") else module)
        with _lock:
            _enabled.add(integ_id)
        return {"ok": True, "id": integ_id, "enabled": True}
    return {"ok": False, "error": f"intégration inconnue: {integ_id} (non déclarée — refus)"}


def disable(integ_id: str) -> Dict[str, Any]:
    with _lock:
        _enabled.discard(integ_id)
    return {"ok": True, "id": integ_id, "enabled": False}


def status() -> Dict[str, Any]:
    return {"module": "integration_hub.py",
            "declarees": len(_registry()),
            "actives": sorted(_enabled),
            "integrations": list()["integrations"]}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False, default=str))
