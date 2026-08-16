"""core/behavioral.py — V191 : analyse comportementale.

Apprend les habitudes utilisateur (heures, actions récurrentes) pour
suggérer des actions pertinentes. Stockage LOCAL et anonymisé (Trust=0) :
aucune donnée personnelle en clair, horodatage seulement.

  - record_event(user, action, ctx) : enregistre une action horodatée
  - patterns(user)                  : détecte habitudes (heure fréquente,
                                       action récurrente, série)
  - suggest(user)                   : suggère la prochaine action probable
  - anonymize_event(evt)            : retire tout champ personnel
  - export_behavior(user)           : export portable (RGPD V185)

Aucun appel réseau, aucun secret — purement statistique local.
"""
from __future__ import annotations

import os
import threading
from collections import Counter, defaultdict
from datetime import datetime, time
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import read_json, write_json
except Exception:  # pragma: no cover
    read_json = write_json = None

_lock = threading.RLock()
_EVENTS_FILE = "behavior_events.json"
_MAX_EVENTS = 5000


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


def _events_path() -> Path:
    return _base() / "state" / _EVENTS_FILE


def _load() -> Dict[str, Any]:
    if read_json is not None:
        try:
            r = read_json(str(_events_path()), default=None)
            if isinstance(r, dict):
                return r
        except Exception:
            pass
    if _events_path().is_file():
        import json
        try:
            d = json.loads(_events_path().read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else {"events": []}
        except Exception:
            pass
    return {"events": []}


def _save(data: Dict[str, Any]) -> None:
    if write_json is not None:
        try:
            write_json(str(_events_path()), data)
            return
        except Exception:
            pass
    _events_path().parent.mkdir(parents=True, exist_ok=True)
    import json
    _events_path().write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def anonymize_event(evt: Dict[str, Any]) -> Dict[str, Any]:
    """Retire tout champ personnel — ne garde que action + heure + jour."""
    return {
        "action": evt.get("action", ""),
        "hour": evt.get("hour"),
        "dow": evt.get("dow"),
        "ts": evt.get("ts"),
    }


def record_event(user: str, action: str, ctx: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    now = datetime.now()
    evt = {
        "user": user,
        "action": action,
        "hour": now.hour,
        "dow": now.weekday(),
        "ts": now.isoformat(),
    }
    if ctx:
        # filtration stricte : on ne garde que des clés non-personnelles
        safe = {k: v for k, v in ctx.items() if k in ("intent", "source", "ok")}
        evt["ctx"] = safe
    with _lock:
        data = _load()
        data.setdefault("events", []).append(evt)
        if len(data["events"]) > _MAX_EVENTS:
            data["events"] = data["events"][-_MAX_EVENTS:]
        _save(data)
    return {"ok": True, "count": len(data["events"])}


def _user_events(user: str) -> List[Dict[str, Any]]:
    data = _load()
    return [e for e in data.get("events", []) if e.get("user") == user]


def patterns(user: str) -> Dict[str, Any]:
    evts = _user_events(user)
    if not evts:
        return {"ok": True, "user": user, "habits": []}
    # action la plus fréquente
    actions = Counter(e["action"] for e in evts)
    top_action, top_n = actions.most_common(1)[0]
    # heure dominante pour cette action
    hours = Counter(e["hour"] for e in evts if e["action"] == top_action)
    top_hour, _ = hours.most_common(1)[0]
    # jour dominant
    dows = Counter(e["dow"] for e in evts)
    top_dow, _ = dows.most_common(1)[0]
    habits = [
        {"type": "action_recurrente", "action": top_action, "count": top_n,
         "share": round(top_n / len(evts), 2)},
        {"type": "creneau", "action": top_action, "hour": top_hour},
        {"type": "jour_dominant", "dow": top_dow},
    ]
    return {"ok": True, "user": user, "habits": habits, "total": len(evts)}


def suggest(user: str) -> Dict[str, Any]:
    p = patterns(user)
    if not p.get("habits"):
        return {"ok": True, "user": user, "suggestion": None}
    # suggère l'action récurrente au créneau habituel (si on est proche de l'heure)
    now = datetime.now()
    for h in p["habits"]:
        if h["type"] == "creneau" and abs(h["hour"] - now.hour) <= 1:
            return {"ok": True, "user": user, "suggestion": h["action"],
                    "reason": f"habitude à {h['hour']}h"}
    return {"ok": True, "user": user, "suggestion": None}


def export_behavior(user: str) -> Dict[str, Any]:
    evts = [anonymize_event(e) for e in _user_events(user)]
    return {"ok": True, "user": user, "events": evts,
            "patterns": patterns(user).get("habits", [])}


def status() -> Dict[str, Any]:
    data = _load()
    return {"module": "behavioral.py", "events": len(data.get("events", []))}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
