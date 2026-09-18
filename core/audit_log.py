"""core/audit_log.py — V198 : audit continu.

Journal d'audit immuable (append-only + hash chaîné) pour tracer toutes
les actions sensibles (Trust=0). Chaque entrée est liée à la précédente
par un hash → falsification détectable. Génère des alertes sur patterns
suspectes (ex: N échecs auth, action admin hors horaire).

  - log(action, user, detail, level) : ajoute une entrée (hash chaîné)
  - verify_chain()                   : valide l'intégrité de la chaîne
  - alerts()                         : patterns suspects détectés
  - export()                         : export portable (RGPD-friendly)
  - status()                        : compte + intégrité

Stockage local, aucun réseau. Le hash utilise SHA-256 (stdlib).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import threading
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import read_json, write_json
except Exception:  # pragma: no cover
    read_json = write_json = None

_lock = threading.RLock()
_AUDIT_FILE = "audit_log.jsonl"
_ALERT_AUTH_FAIL = 5  # N échecs auth -> alerte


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


def _path() -> Path:
    return _base() / "state" / _AUDIT_FILE


def _hash(entry: Dict[str, Any], prev: str) -> str:
    payload = json.dumps(entry, sort_keys=True, ensure_ascii=False) + prev
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _load() -> List[Dict[str, Any]]:
    p = _path()
    if not p.exists():
        return []
    lines = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    return [json.loads(l) for l in lines]


def _append(entry: Dict[str, Any]) -> None:
    p = _path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def log(action: str, user: str = "system", detail: str = "",
        level: str = "info") -> Dict[str, Any]:
    ts = datetime.now().isoformat()
    with _lock:                       # lecture + écriture atomiques
        chain = _load()
        prev = chain[-1].get("hash", "0" * 64) if chain else "0" * 64
        entry = {"ts": ts, "action": action, "user": user,
                 "detail": detail, "level": level}
        h = _hash(entry, prev)
        entry["hash"] = h
        entry["prev"] = prev
        _append(entry)
    return {"ok": True, "hash": h}


def verify_chain() -> Dict[str, Any]:
    chain = _load()
    prev = "0" * 64
    for i, e in enumerate(chain):
        expected = _hash({k: e[k] for k in ("ts", "action", "user", "detail", "level")},
                        prev)
        if not hmac_compare(expected, e.get("hash", "")):
            return {"ok": False, "integrity": False,
                    "broken_at": i, "total": len(chain)}
        prev = e.get("hash", prev)
    return {"ok": True, "integrity": True, "total": len(chain)}


def hmac_compare(a: str, b: str) -> bool:
    """Compare deux chaînes en temps constant (stdlib hmac.compare_digest)."""
    if not isinstance(a, str) or not isinstance(b, str):
        return False
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def alerts() -> Dict[str, Any]:
    chain = _load()
    auth_fails = [e for e in chain if e.get("action") == "auth_fail"]
    by_user = Counter(e.get("user") for e in auth_fails)
    suspicious = {u: n for u, n in by_user.items() if n >= _ALERT_AUTH_FAIL}
    admin_off_hours = [
        e for e in chain
        if e.get("action", "").startswith("admin") and _off_hours(e.get("ts", ""))
    ]
    return {"ok": True, "auth_fail_alerts": suspicious,
            "admin_off_hours": len(admin_off_hours)}


def _off_hours(ts: str) -> bool:
    try:
        h = datetime.fromisoformat(ts).hour
        return h < 7 or h >= 22
    except Exception:
        return False


def export() -> Dict[str, Any]:
    chain = _load()
    # anonymise : retire les détails potentiellement personnels
    clean = [{"ts": e["ts"], "action": e["action"], "level": e["level"]}
             for e in chain]
    return {"ok": True, "entries": clean, "total": len(clean)}


def status() -> Dict[str, Any]:
    chain = _load()
    v = verify_chain()
    return {"module": "audit_log.py", "entries": len(chain),
            "integrity": v.get("integrity", False)}


if __name__ == "__main__":
    import json
    log("auth_fail", "admin", "mauvais mot de passe")
    print(json.dumps(status(), indent=2, ensure_ascii=False))
