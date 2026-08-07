"""alerts.py - M13 : alertes proactives (regles locales, 100% offline).

Moteur de regles "si X alors alerte". Les regles sont evaluees contre l'etat
recent (journal de presence, dernieres reconnaissances). Les alertes sont
consignees dans GAIA_BASE/memory/alerts.jsonl (horodatage + motif + details).

Regles predefinies (type):
  - "presence_nuit"      : entree detectee entre 22h et 6h
  - "inconnu"            : visage inconnu detecte (face non enregistree)
  - "absence_longue"     : aucune presence depuis > N heures
  - "usb_nouveau"        : nouveau peripherique USB (voir usb_watch)

Chaque regle: {type, enabled, params:{...}}. Persistees dans alerts_rules.json.
"""
import os
import re
import json
import time
from datetime import datetime, timedelta

import gaia_common as gc

BASE_GAIA = gc.GAIA_BASE
MEM = os.path.join(str(BASE_GAIA), "memory")
RULES_FILE = os.path.join(MEM, "alerts_rules.json")
ALERTS_FILE = os.path.join(MEM, "alerts.jsonl")


DEFAULT_RULES = [
    {"type": "presence_nuit", "enabled": True, "params": {"debut": 22, "fin": 6}},
    {"type": "inconnu", "enabled": True, "params": {"seuil": 0.45}},
    {"type": "absence_longue", "enabled": False, "params": {"heures": 12}},
]


def _now():
    return datetime.now()


def load_rules():
    if os.path.exists(RULES_FILE):
        try:
            with open(RULES_FILE, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
        except Exception:
            pass
    return [dict(r) for r in DEFAULT_RULES]


def save_rules(rules):
    os.makedirs(MEM, exist_ok=True)
    tmp = RULES_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=1)
    os.replace(tmp, RULES_FILE)


def _append_alert(entry):
    os.makedirs(MEM, exist_ok=True)
    tmp = ALERTS_FILE + ".tmp"
    # append simple, pas de tmp risque: on ouvre en append direct
    with open(ALERTS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def list_alerts(limit=50):
    out = []
    if os.path.exists(ALERTS_FILE):
        try:
            with open(ALERTS_FILE, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            out.append(json.loads(line))
                        except Exception:
                            pass
        except Exception:
            pass
    return out[-max(1, min(200, int(limit))):]


def _hour_in_window(hour, debut, fin):
    if debut <= fin:
        return debut <= hour < fin
    return hour >= debut or hour < fin


def evaluate(presence_events=None, last_recognition=None, usb_added=None):
    """Evalue les regles actives. Retourne la liste des nouvelles alertes creees.
    Args:
      presence_events: liste de {iso, event:'enter'/'exit', name}
      last_recognition: dict {name, score, is_unknown} (derniere reco visage)
      usb_added: liste de peripheriques ajoutes (usb_watch)
    """
    rules = load_rules()
    now = _now()
    created = []
    for r in rules:
        if not r.get("enabled"):
            continue
        t = r.get("type")
        p = r.get("params", {})
        if t == "presence_nuit":
            if presence_events:
                last = presence_events[-1]
                try:
                    hh = datetime.fromisoformat(last["iso"]).hour
                except Exception:
                    hh = now.hour
                if last.get("event") == "enter" and _hour_in_window(hh, p.get("debut", 22), p.get("fin", 6)):
                    a = {"ts": now.isoformat(timespec="seconds"), "rule": t,
                         "msg": f"Entree detectee la nuit ({hh}h) : {last.get('name','?')}"}
                    _append_alert(a); created.append(a)
        elif t == "inconnu":
            if last_recognition and last_recognition.get("is_unknown") and \
               last_recognition.get("score", 0) >= p.get("seuil", 0.45):
                a = {"ts": now.isoformat(timespec="seconds"), "rule": t,
                     "msg": f"Visage inconnu detecte (score {last_recognition.get('score'):.2f})"}
                _append_alert(a); created.append(a)
        elif t == "absence_longue":
            heures = p.get("heures", 12)
            if presence_events:
                last = presence_events[-1]
                try:
                    last_dt = datetime.fromisoformat(last["iso"])
                    if now - last_dt > timedelta(hours=heures):
                        a = {"ts": now.isoformat(timespec="seconds"), "rule": t,
                             "msg": f"Aucune presence depuis > {heures}h"}
                        _append_alert(a); created.append(a)
                except Exception:
                    pass
        elif t == "usb_nouveau":
            if usb_added:
                for d in usb_added:
                    a = {"ts": now.isoformat(timespec="seconds"), "rule": t,
                         "msg": f"Nouveau peripherique USB: {d.get('name')} [{d.get('vid')}:{d.get('pid')}]"}
                    _append_alert(a); created.append(a)
    return created


def clear_alerts():
    if os.path.exists(ALERTS_FILE):
        os.remove(ALERTS_FILE)
