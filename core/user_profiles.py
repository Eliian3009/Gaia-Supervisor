"""core/user_profiles.py — V147 : profils utilisateurs.

Trust, préférences et historique PAR PROFIL, avec switch à chaud :
  - get_active() / set_active(name) — le profil courant, sans redémarrage.
  - get_pref(key, default) / set_pref(key, value) — préférences par profil.
  - trust_level() — Trust (0/1) par profil (V147 : garde-fous par utilisateur).
  - history() — journal des actions du profil courant (ring buffer).

Persistance : <GAIA_BASE>/state/profiles.json — {active, profiles: {...}}.
Écriture atomique via core/state_store (tmp + rename). Aucun secret dans les
profils (Trust=0 : un profil ne stocke jamais de credential).

Exemple :
    set_active("julien")          # switch à chaud
    set_pref("theme", "sombre")
    get_pref("theme")             # -> "sombre" (profil julien)
    set_active("guest")
    get_pref("theme")             # -> défaut (profil guest)
"""
from __future__ import annotations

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
_DEFAULT_PROFILE = "principal"
_MAX_HISTORY = 100

DEFAULTS: Dict[str, Any] = {
    "theme": "auto",
    "lang": "fr",
    "ton": "leger",
    "notifications": True,
    "trust": 0,
    "camera_preview": True,
}


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "profiles.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "profiles.json"


def _load() -> Dict[str, Any]:
    if read_json is not None:
        try:
            data = read_json(_state_path(), default=None)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    if _state_path().is_file():
        import json
        try:
            data = json.loads(_state_path().read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    return {"active": _DEFAULT_PROFILE, "profiles": {}}


def _save(data: Dict[str, Any]) -> None:
    if write_json is not None:
        try:
            write_json(_state_path(), data)
            return
        except Exception:
            pass
    _state_path().parent.mkdir(parents=True, exist_ok=True)
    import json
    _state_path().write_text(json.dumps(data, indent=2, ensure_ascii=False),
                             encoding="utf-8")


def _ensure_profile(data: Dict[str, Any], name: str) -> Dict[str, Any]:
    profiles = data.setdefault("profiles", {})
    if name not in profiles:
        profiles[name] = {"prefs": {}, "history": []}
    return profiles[name]


def list_profiles() -> List[str]:
    with _lock:
        data = _load()
        return sorted(data.get("profiles", {}).keys()) or [_DEFAULT_PROFILE]


def get_active() -> str:
    with _lock:
        return _load().get("active", _DEFAULT_PROFILE)


def set_active(name: str) -> Dict[str, Any]:
    """Switch de profil à chaud (V147 : sans redémarrage)."""
    name = (name or "").strip().lower().replace(" ", "_")
    if not name or not name.replace("_", "").isalnum():
        return {"ok": False, "error": "nom de profil invalide"}
    with _lock:
        data = _load()
        _ensure_profile(data, name)
        data["active"] = name
        _save(data)
        return {"ok": True, "active": name}


def create_profile(name: str, prefs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    name = (name or "").strip().lower().replace(" ", "_")
    if not name or not name.replace("_", "").isalnum():
        return {"ok": False, "error": "nom de profil invalide"}
    with _lock:
        data = _load()
        prof = _ensure_profile(data, name)
        if prefs:
            prof["prefs"].update({k: v for k, v in prefs.items() if k in DEFAULTS})
        _save(data)
        return {"ok": True, "name": name}


def get_pref(key: str, default: Any = None) -> Any:
    with _lock:
        data = _load()
        prof = _ensure_profile(data, data.get("active", _DEFAULT_PROFILE))
        return prof["prefs"].get(key, DEFAULTS.get(key, default))


def set_pref(key: str, value: Any) -> Dict[str, Any]:
    if key not in DEFAULTS:
        return {"ok": False, "error": f"préférence inconnue: {key}"}
    with _lock:
        data = _load()
        prof = _ensure_profile(data, data.get("active", _DEFAULT_PROFILE))
        prof["prefs"][key] = value
        _save(data)
        return {"ok": True, "key": key, "value": value}


def trust_level() -> int:
    """Trust du profil actif (0 = aucune mutation sans confirmation)."""
    t = get_pref("trust", 0)
    return 1 if t in (1, True, "1", "true") else 0


def log_action(action: str, detail: str = "") -> Dict[str, Any]:
    with _lock:
        data = _load()
        prof = _ensure_profile(data, data.get("active", _DEFAULT_PROFILE))
        import time
        entry = {"ts": time.time(), "action": action, "detail": detail[:200]}
        prof["history"].append(entry)
        prof["history"] = prof["history"][-_MAX_HISTORY:]
        _save(data)
        return {"ok": True}


def history(limit: int = 20) -> List[Dict[str, Any]]:
    with _lock:
        data = _load()
        prof = _ensure_profile(data, data.get("active", _DEFAULT_PROFILE))
        return list(reversed(prof["history"][-limit:]))


def status() -> Dict[str, Any]:
    with _lock:
        data = _load()
        active = data.get("active", _DEFAULT_PROFILE)
        prof = _ensure_profile(data, active)
        return {
            "module": "user_profiles.py",
            "active": active,
            "profiles": sorted(data.get("profiles", {}).keys()),
            "trust": trust_level(),
            "prefs": {k: prof["prefs"].get(k, DEFAULTS.get(k)) for k in DEFAULTS},
            "history_len": len(prof["history"]),
        }


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
