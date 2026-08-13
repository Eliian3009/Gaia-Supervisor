"""core/proactive.py — V153 : Ga-ia proactive.

Génère des suggestions NON sollicitées, fondées sur le contexte réel
(mémoire épisodique V151, règles V148, observabilité V145), à fréquence
bornée (jamais de spam).

  - maybe_suggest()    : retourne 0..1 suggestion pertinente (ou None)
  - suggest_now()      : force une suggestion (test/démo)
  - ack(id)            : accuse réception (ne resuggère pas)
  - history()          : suggestions récentes (déjà proposées)

Heuristiques (Trust=0, zéro LLM par défaut) :
  - reprise          : détection récurrente similaire -> "veux-tu une règle ?"
  - backup           : dernier backup > N jours -> "je peux sauvegarder"
  - frag                       : fragment d'activité inhabituelle -> silence

Fréquence bornée : au plus 1 suggestion / _MIN_INTERVAL_S (par défaut 4 h),
persistée (state/proactive.json) — jamais plus d'une suggestion par fenêtre.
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
_MIN_INTERVAL_S = 4 * 3600       # 1 suggestion / 4 h max
_BACKUP_STALE_DAYS = 7           # backup considéré vieux après 7 jours
_RECUR_SIMILARITY = 0.45         # seuil similarité pour « récurrent »


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "proactive.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "proactive.json"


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
    return {"last_suggested": 0.0, "acknowledged": [], "history": []}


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


def _last_backup_age_days() -> Optional[float]:
    """Âge (jours) du dernier backup V146, ou None si jamais sauvegardé."""
    try:
        from core.gaia_backup import list_backups
        backups = list_backups()
        if not backups:
            return None
        newest = backups[0]["name"]  # trié desc (le plus récent d'abord)
        ts_part = newest.replace("gaia_", "").split("_")[0]
        import datetime
        d = datetime.datetime.strptime(ts_part, "%Y%m%d").date()
        return (datetime.date.today() - d).days
    except Exception:
        return None


def _suggestion_backup() -> Optional[Dict[str, Any]]:
    age = _last_backup_age_days()
    if age is None:
        return {"id": "pro_backup_1", "type": "backup",
                "message": "Aucun backup depuis l'installation — je peux en créer un maintenant (V146)."}
    if age >= _BACKUP_STALE_DAYS:
        return {"id": "pro_backup_2", "type": "backup",
                "message": f"Dernier backup il y a {age} j — je peux en refaire un."}
    return None


def _suggestion_recurrence() -> Optional[Dict[str, Any]]:
    """Détection d'événements récurrents similaires (mémoire épisodique)."""
    try:
        from core.episodic_memory import timeline, stats
        evts = timeline(hours=24, limit=50)
        if len(evts) < 4:
            return None
        texts = [e.get("evt", "") for e in evts]
        from core.episodic_memory import _similarity
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                if _similarity(texts[i], texts[j]) >= _RECUR_SIMILARITY:
                    return {"id": "pro_recur_1", "type": "recurrence",
                            "message": f"J'ai vu « {texts[i][:40]} » plusieurs fois — veux-tu que je crée une règle d'automatisation ?"}
    except Exception:
        pass
    return None


def _suggestion_system() -> Optional[Dict[str, Any]]:
    try:
        from core.observability import snapshot
        s = snapshot(include_peer=True)
        if s.get("global") == "critique":
            return {"id": "pro_sys_1", "type": "system",
                    "message": "État système critique — je peux lancer un diagnostic détaillé."}
        peer = s.get("peer", {})
        if peer and peer.get("state") == "down" and s.get("local", {}).get("ok"):
            return {"id": "pro_sys_2", "type": "system",
                    "message": "Le nœud distant (Mini-PC) est hors ligne — vérifie le lien RJ45."}
    except Exception:
        pass
    return None


_GENERATORS = [_suggestion_backup, _suggestion_system, _suggestion_recurrence]


def _seen_before(data: Dict[str, Any], sug_id: str) -> bool:
    return sug_id in data.get("acknowledged", []) or any(
        h.get("id") == sug_id for h in data.get("history", []))


def suggest_now(_generators: Optional[List] = None) -> Optional[Dict[str, Any]]:
    """Force une suggestion maintenant (démo/test). Ne re-suggère pas un
    même type déjà proposé."""
    with _lock:
        data = _load()
        for gen in (_generators or _GENERATORS):
            try:
                sug = gen()
            except Exception:
                continue
            if sug and not _seen_before(data, sug["id"]):
                entry = dict(sug)
                entry["ts"] = time.time()
                data.setdefault("history", []).append(entry)
                data["history"] = data["history"][-20:]
                data["last_suggested"] = time.time()
                _save(data)
                return entry
    return None


def maybe_suggest(_generators: Optional[List] = None) -> Optional[Dict[str, Any]]:
    """1 suggestion max par fenêtre (_MIN_INTERVAL_S). Respecte l'acknowledge."""
    with _lock:
        data = _load()
    now = time.time()
    if now - float(data.get("last_suggested", 0.0)) < _MIN_INTERVAL_S:
        return None  # fenêtre de silence : pas de spam
    return suggest_now(_generators=_generators)


def ack(sug_id: str) -> Dict[str, Any]:
    """Accuse réception : la suggestion ne reviendra plus."""
    with _lock:
        data = _load()
        acked = data.setdefault("acknowledged", [])
        if sug_id not in acked:
            acked.append(sug_id)
        # retire de l'historique visible
        data["history"] = [h for h in data.get("history", []) if h.get("id") != sug_id]
        _save(data)
        return {"ok": True, "acknowledged": sug_id}


def history(limit: int = 10) -> List[Dict[str, Any]]:
    with _lock:
        data = _load()
        return list(reversed(data.get("history", [])[-limit:]))


def stats() -> Dict[str, Any]:
    with _lock:
        data = _load()
    return {"module": "proactive.py",
            "suggestions": len(data.get("history", [])),
            "acknowledged": len(data.get("acknowledged", [])),
            "interval_s": _MIN_INTERVAL_S,
            "derniere": data.get("last_suggested", 0.0)}


if __name__ == "__main__":
    import json
    print(json.dumps(stats(), indent=2, ensure_ascii=False))
