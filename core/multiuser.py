"""core/multiuser.py — V176 : multi-utilisateur complet.

Gère plusieurs utilisateurs avec rôles et permissions, au-dessus des profils
(V147). Chaque session est liée à un utilisateur ; les actions sensibles
vérifient le rôle.

  - add_user(name, role, password_hash) : crée un utilisateur
  - authenticate(name, password)        : vérifie le mot de passe (bcrypt-like)
  - get_user(name)                      : profil + rôle + permissions
  - can(user, permission)               : vérifie une permission
  - set_active_user(name)               : définit la session courante
  - active_user()                       : utilisateur de la session

Rôles par défaut :
  - admin   : toutes permissions (*)
  - user    : lecture + actions courantes (mémoire, règles, chat)
  - guest   : lecture seule (mémoire, status)

Sécurité Trust=0 : mots de passe jamais en clair (hash SHA-256 + sel).
Pas de stockage de secrets utilisateur dans le dépôt.
"""
from __future__ import annotations

import hashlib
import os
import threading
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
_ROLES: Dict[str, List[str]] = {
    "admin": ["*"],
    "user": ["memory:read", "memory:write", "rules:read", "rules:write",
             "chat", "status:read", "marketplace:read", "marketplace:write"],
    "guest": ["memory:read", "status:read"],
}
_ACTIVE: Optional[str] = None


def _state_path() -> str:
    env = os.environ.get("GAIA_BASE")
    if env:
        p = os.path.join(env, "state", "users.json")
    else:
        try:
            if gc is not None:
                base = str(gc.cfg("base", "")) or os.getcwd()
            else:
                base = os.getcwd()
        except Exception:
            base = os.getcwd()
        p = os.path.join(base, "state", "users.json")
    return p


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
    return {"users": {}}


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
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False),
                          encoding="utf-8")


def _hash(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def add_user(name: str, role: str = "user", password: str = "") -> Dict[str, Any]:
    name = (name or "").strip()
    if not name:
        return {"ok": False, "error": "nom requis"}
    if role not in _ROLES:
        return {"ok": False, "error": f"rôle inconnu: {role}"}
    with _lock:
        data = _load()
        if name in data["users"]:
            return {"ok": False, "error": f"utilisateur existe: {name}"}
        salt = os.urandom(8).hex()
        data["users"][name] = {
            "role": role,
            "salt": salt,
            "hash": _hash(password, salt),
        }
        _save(data)
        return {"ok": True, "name": name, "role": role}


def authenticate(name: str, password: str) -> Dict[str, Any]:
    with _lock:
        data = _load()
        u = data["users"].get(name)
        if u is None:
            return {"ok": False, "error": "utilisateur inconnu"}
        if _hash(password, u["salt"]) != u["hash"]:
            return {"ok": False, "error": "mot de passe incorrect"}
    return {"ok": True, "name": name, "role": u["role"]}


def get_user(name: str) -> Dict[str, Any]:
    with _lock:
        data = _load()
        u = data["users"].get(name)
        if u is None:
            return {"ok": False, "error": "utilisateur inconnu"}
        return {"ok": True, "name": name, "role": u["role"],
                "permissions": _ROLES.get(u["role"], [])}


def can(name: str, permission: str) -> bool:
    u = get_user(name)
    if not u.get("ok"):
        return False
    perms = u["permissions"]
    return "*" in perms or permission in perms


def set_active_user(name: str) -> Dict[str, Any]:
    global _ACTIVE
    u = get_user(name)
    if not u.get("ok"):
        return u
    _ACTIVE = name
    return {"ok": True, "active": name}


def active_user() -> Optional[str]:
    return _ACTIVE


def list_users() -> Dict[str, Any]:
    with _lock:
        data = _load()
        return {"ok": True, "users": {n: {"role": u["role"]}
                                       for n, u in data["users"].items()}}


def status() -> Dict[str, Any]:
    with _lock:
        data = _load()
    return {"module": "multiuser.py", "users": len(data.get("users", {})),
            "roles": list(_ROLES.keys()), "active": _ACTIVE}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
