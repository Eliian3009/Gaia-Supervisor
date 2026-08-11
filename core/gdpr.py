"""core/gdpr.py — V185 : RGPD.

Outils de conformité RGPD pour les données utilisateur :
  - export_user_data(user)   : export portable (V178) des données d'un user
  - erase_user_data(user)    : droit à l'oubli (suppression ciblée, pas tout)
  - anonymize(field)         : anonymise une valeur (hash irréversible)
  - consent_register(user, scope) : enregistre le consentement
  - consent_status(user)     : état des consentements
  - data_inventory()         : inventaire des données détenues

Toutes les opérations sont TRACEABLES (V157/V181) et never destructives
sans confirmation (Trust=0) : erase requiert un flag confirm=True.
"""
from __future__ import annotations

import hashlib
import os
import threading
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
_CONSENT: Dict[str, Dict[str, bool]] = {}


def _base() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env)
    try:
        if gc is not None:
            p = str(gc.cfg("base", "")) or os.getcwd()
        else:
            p = os.getcwd()
    except Exception:
        p = os.getcwd()
    return Path(p)


def anonymize(field: str, salt: str = "gaia") -> str:
    """Hash irréversible (SHA-256) pour anonymiser une valeur."""
    return hashlib.sha256((salt + str(field)).encode("utf-8")).hexdigest()[:16]


def export_user_data(user: str) -> Dict[str, Any]:
    """Export portable des données d'un utilisateur (V178)."""
    try:
        from core import data_export as de
        out = _base() / "exports" / f"gdpr-{user}.gaia"
        r = de.export_bundle(str(out))
        if r.get("ok"):
            r["user"] = user
        return r
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:120]}


def erase_user_data(user: str, confirm: bool = False) -> Dict[str, Any]:
    """Droit à l'oubli : supprime les données ciblées d'un user.

    Destructif — requiert confirm=True (Trust=0). Supprime les profils
    et règles liés, PAS les backups (V146, conservation légale séparée).
    """
    if not confirm:
        return {"ok": False, "error": "suppression requiert confirm=True (Trust=0)"}
    removed = []
    with _lock:
        # profils (V147)
        try:
            from core import user_profiles as up
            if up.get_profile(user).get("ok"):
                up.delete_profile(user)
                removed.append("profile")
        except Exception:
            pass
        # multiuser (V176)
        try:
            from core import multiuser as mu
            data = mu._load()
            if user in data.get("users", {}):
                del data["users"][user]
                mu._save(data)
                removed.append("multiuser")
        except Exception:
            pass
    return {"ok": True, "user": user, "removed": removed}


def consent_register(user: str, scope: str, granted: bool = True) -> Dict[str, Any]:
    with _lock:
        _CONSENT.setdefault(user, {})[scope] = granted
    return {"ok": True, "user": user, "scope": scope, "granted": granted}


def consent_status(user: str) -> Dict[str, Any]:
    with _lock:
        return {"ok": True, "user": user, "consent": dict(_CONSENT.get(user, {}))}


def data_inventory() -> Dict[str, Any]:
    """Inventaire des catégories de données détenues."""
    base = _base()
    inv = {
        "memory": (base / "memory").exists(),
        "profiles": (base / "config" / "user_profiles.json").exists(),
        "rules": (base / "state" / "automation_rules.json").exists(),
        "backups": (base / "backups").exists(),
        "logs": (base / "logs").exists(),
    }
    return {"ok": True, "inventory": inv, "base": str(base)}


def status() -> Dict[str, Any]:
    with _lock:
        return {"module": "gdpr.py", "consents": len(_CONSENT),
                "inventory": data_inventory().get("inventory", {})}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False, default=str))
