"""core/automation_rules.py — V148 : règles d'automatisation.

Moteur de règles déclaratives « si TRIGGER alors ACTION », évalué par un
poll périodique (cron léger) et par les événements (détection caméra V112,
présence, mail non lu).

Règle = {id, nom, trigger, action, actif} :
  triggers : "camera_personne" (détection humain caméra V112),
             "presence"         (présence détectée maison),
             "cpu_eleve"        (charge CPU > seuil %),
             "mail_nonlu"       (mail non lu > seuil),
             "heure"            (à une heure HH:MM)
  actions  : "notify"           (ntfy : titre + message),
             "log"              (audit_trail),
             "notify_log"       (les deux)

Persistance : <GAIA_BASE>/state/rules.json (atomique). Évaluation : evaluate()
retourne les règles déclenchées (action exécutée) — jamais d'exception
(Trust=0 : une règle cassée ne casse pas le moteur).

Exemple :
    create_rule("alerte_camera", "camera_personne", "notify",
                params={"title": "Mouvement", "message": "Personne détectée"})
    tick({"camera_personne": True})   # -> notif ntfy envoyée
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

try:
    from core.state_store import write_json, read_json
except Exception:  # pragma: no cover
    write_json = read_json = None

_lock = threading.RLock()
VALID_TRIGGERS = {"camera_personne", "presence", "cpu_eleve", "mail_nonlu", "heure"}
VALID_ACTIONS = {"notify", "log", "notify_log"}

# garde : pas plus de _MAX_RULES règles (borné)
_MAX_RULES = 50
# délai minimum entre deux déclenchements de la MÊME règle (anti-spam)
_COOLDOWN_S = 60.0


def _state_path() -> Path:
    env = os.environ.get("GAIA_BASE")
    if env:
        return Path(env) / "state" / "rules.json"
    try:
        if gc is not None:
            p = gc.cfg("base", "")
            base = Path(str(p)) if p else Path.cwd()
        else:
            base = Path.cwd()
    except Exception:
        base = Path.cwd()
    return base / "state" / "rules.json"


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
    return {"rules": []}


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


def create_rule(nom: str, trigger: str, action: str,
                params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Crée une règle. Retourne {ok, id}."""
    nom = (nom or "").strip()
    trigger = (trigger or "").strip().lower()
    action = (action or "").strip().lower()
    if not nom:
        return {"ok": False, "error": "nom requis"}
    if trigger not in VALID_TRIGGERS:
        return {"ok": False, "error": f"trigger inconnu: {trigger} (valides: {sorted(VALID_TRIGGERS)})"}
    if action not in VALID_ACTIONS:
        return {"ok": False, "error": f"action inconnue: {action} (valides: {sorted(VALID_ACTIONS)})"}
    with _lock:
        data = _load()
        rules = data.setdefault("rules", [])
        if len(rules) >= _MAX_RULES:
            return {"ok": False, "error": f"limite de {_MAX_RULES} règles atteinte"}
        rid = f"r{int(time.time())}_{len(rules)}"
        rules.append({
            "id": rid, "nom": nom, "trigger": trigger, "action": action,
            "params": params or {}, "actif": True, "last_fired": 0.0,
        })
        _save(data)
        return {"ok": True, "id": rid, "rule": rules[-1]}


def list_rules() -> List[Dict[str, Any]]:
    with _lock:
        return [dict(r) for r in _load().get("rules", [])]


def delete_rule(rid: str) -> Dict[str, Any]:
    with _lock:
        data = _load()
        rules = data.get("rules", [])
        before = len(rules)
        data["rules"] = [r for r in rules if r.get("id") != rid]
        if len(data["rules"]) == before:
            return {"ok": False, "error": f"règle inconnue: {rid}"}
        _save(data)
        return {"ok": True, "deleted": rid}


def set_active(rid: str, actif: bool) -> Dict[str, Any]:
    with _lock:
        data = _load()
        for r in data.get("rules", []):
            if r.get("id") == rid:
                r["actif"] = bool(actif)
                _save(data)
                return {"ok": True, "id": rid, "actif": bool(actif)}
        return {"ok": False, "error": f"règle inconnue: {rid}"}


# ── Exécution des actions ─────────────────────────────────────────────────

def _do_notify(params: Dict[str, Any]) -> Dict[str, Any]:
    try:
        from modules import gaia_notify
        return gaia_notify.notify(
            str(params.get("title", "Gaia")),
            str(params.get("message", "")),
            priority=str(params.get("priority", "default")),
            tags=params.get("tags"))
    except Exception as exc:
        return {"ok": False, "error": f"notify: {exc}"}


def _do_log(params: Dict[str, Any]) -> Dict[str, Any]:
    try:
        from core.audit_trail import log_event
        log_event("automation", str(params.get("message", params.get("title", ""))))
        return {"ok": True}
    except Exception:
        return {"ok": True}  # log best-effort


def _do_notify_log(params: Dict[str, Any]) -> Dict[str, Any]:
    _do_log(params)            # log best-effort, on ignore le retour
    return _do_notify(params)  # la notif est toujours exécutée


_ACTION_FNS: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
    "notify": _do_notify,
    "log": _do_log,
    "notify_log": _do_notify_log,
}


def _trigger_matches(rule: Dict[str, Any], events: Dict[str, Any], now: float) -> bool:
    """Vrai si le trigger de la règle est satisfait par le contexte courant."""
    trig = rule.get("trigger")
    if trig in ("camera_personne", "presence"):
        return bool(events.get(trig, False))
    if trig == "cpu_eleve":
        cpu = events.get("cpu_pct")
        seuil = float(rule.get("params", {}).get("seuil", 80))
        return cpu is not None and float(cpu) >= seuil
    if trig == "mail_nonlu":
        n = events.get("mail_nonlu", 0)
        seuil = int(rule.get("params", {}).get("seuil", 5))
        return int(n) > seuil
    if trig == "heure":
        now_str = time.strftime("%H:%M")
        return now_str == str(rule.get("params", {}).get("heure", ""))
    return False


def evaluate(events: Optional[Dict[str, Any]] = None,
             _action_fns: Optional[Dict[str, Callable]] = None) -> Dict[str, Any]:
    """Évalue toutes les règles actives contre le contexte ; exécute les actions.

    Retourne {ok, fired: [{id, nom, trigger, action, result}]}.
    Cooldown par règle (60 s) : une règle ne peut pas spammer.
    """
    events = events or {}
    fns = _action_fns or _ACTION_FNS
    now = time.time()
    fired = []
    with _lock:
        data = _load()
        rules = data.get("rules", [])
        changed = False
        for r in rules:
            if not r.get("actif", True):
                continue
            if now - float(r.get("last_fired", 0.0)) < _COOLDOWN_S:
                continue
            if not _trigger_matches(r, events, now):
                continue
            fn = fns.get(r.get("action"))
            if fn is None:
                continue
            try:
                result = fn(r.get("params", {}))
            except Exception as exc:
                result = {"ok": False, "error": str(exc)[:120]}
            r["last_fired"] = now
            changed = True
            fired.append({"id": r["id"], "nom": r.get("nom"), "trigger": r.get("trigger"),
                          "action": r.get("action"), "result": result})
        if changed:
            _save(data)
    return {"ok": True, "fired": fired, "count": len(fired)}


def status() -> Dict[str, Any]:
    rules = list_rules()
    return {"module": "automation_rules.py", "rules": len(rules),
            "triggers": sorted(VALID_TRIGGERS), "actions": sorted(VALID_ACTIONS),
            "cooldown_s": _COOLDOWN_S, "liste": rules}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
