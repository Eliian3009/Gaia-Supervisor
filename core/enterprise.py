"""core/enterprise.py — V181 : mode entreprise.

Gestion centralisée multi-organisation pour le déploiement en entreprise :
  - Organization       : tenant avec politique et quota
  - Member             : utilisateur lié à une org (réutilise V176)
  - Policy             : garde-fous par org (étend V177)
  - audit trail        : toutes les actions tracées (étend V157)

  - create_org(name, policy)   : crée un tenant
  - add_member(org, user, role) : lie un utilisateur (V176) à une org
  - set_org_policy(org, policy) : fixe les garde-fous (V177)
  - check(org, action)          : vérifie une action contre la politique org
  - audit(org, action, ok)      : trace (V157)

Sécurité Trust=0 : politique par défaut restrictive (deny) sauf allowlist ;
aucune donnée utilisateur sensible exportée (mots de passe V176 exclus).
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import write_json, read_json
except Exception:  # pragma: no cover
    write_json = read_json = None

_lock = threading.RLock()
_AUDIT: Dict[str, List[Dict[str, Any]]] = {}


def _state_path() -> str:
    env = os.environ.get("GAIA_BASE")
    if env:
        return os.path.join(env, "state", "enterprise.json")
    try:
        if gc is not None:
            base = str(gc.cfg("base", "")) or os.getcwd()
        else:
            base = os.getcwd()
    except Exception:
        base = os.getcwd()
    return os.path.join(base, "state", "enterprise.json")


def _load() -> Dict[str, Any]:
    path = _state_path()
    if read_json is not None:
        try:
            data = read_json(path, default=None)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    if os.path.isfile(path):
        import json
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"orgs": {}, "members": {}}


def _save(data: Dict[str, Any]) -> None:
    path = _state_path()
    if write_json is not None:
        try:
            write_json(path, data)
            return
        except Exception:
            pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    import json
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def create_org(name: str, policy: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    name = (name or "").strip()
    if not name:
        return {"ok": False, "error": "nom requis"}
    with _lock:
        data = _load()
        if name in data["orgs"]:
            return {"ok": False, "error": f"org existe: {name}"}
        # politique par défaut restrictive (deny sauf allowlist)
        data["orgs"][name] = {
            "policy": policy or {"default": "deny", "allow": ["memory:read", "status:read"]},
            "created": time.time(),
        }
        _save(data)
        return {"ok": True, "org": name, "policy": data["orgs"][name]["policy"]}


def add_member(org: str, user: str, role: str = "user") -> Dict[str, Any]:
    with _lock:
        data = _load()
        if org not in data["orgs"]:
            return {"ok": False, "error": f"org inconnu: {org}"}
        data.setdefault("members", {})[f"{org}:{user}"] = {"org": org, "user": user, "role": role}
        _save(data)
        return {"ok": True, "org": org, "user": user, "role": role}


def set_org_policy(org: str, policy: Dict[str, Any]) -> Dict[str, Any]:
    with _lock:
        data = _load()
        if org not in data["orgs"]:
            return {"ok": False, "error": f"org inconnu: {org}"}
        data["orgs"][org]["policy"] = policy
        _save(data)
        return {"ok": True, "org": org, "policy": policy}


def check(org: str, action: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Vérifie une action contre la politique de l'org (étend V177)."""
    context = context or {}
    with _lock:
        data = _load()
        o = data["orgs"].get(org)
        if o is None:
            return {"ok": False, "error": f"org inconnu: {org}"}
        pol = o["policy"]
    default = pol.get("default", "deny")
    allow = pol.get("allow", [])
    # allowlist explicite (contexte) ou politique
    if action in allow or context.get("allow"):
        decision = "allow"
    elif default == "allow":
        decision = "allow"
    else:
        decision = "deny"
    return {"ok": True, "org": org, "action": action, "decision": decision,
            "policy": pol}


def audit(org: str, action: str, ok: bool, reason: str = "") -> Dict[str, Any]:
    with _lock:
        _AUDIT.setdefault(org, []).append(
            {"org": org, "action": action, "ok": ok, "reason": reason, "ts": time.time()})
        if len(_AUDIT[org]) > 500:
            _AUDIT[org] = _AUDIT[org][-500:]
    return {"ok": True, "org": org, "count": len(_AUDIT[org])}


def list_orgs() -> Dict[str, Any]:
    with _lock:
        data = _load()
        return {"ok": True, "orgs": {n: o["policy"] for n, o in data["orgs"].items()}}


def status() -> Dict[str, Any]:
    with _lock:
        data = _load()
    return {"module": "enterprise.py", "orgs": len(data.get("orgs", {})),
            "members": len(data.get("members", {})), "audit_total": sum(len(v) for v in _AUDIT.values())}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
