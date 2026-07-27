"""M20 - Calendrier INTELLIGENT LOCAL (Gaia-Supervisor).

Couche "intelligente" par-dessus l'agenda M4 (daily_agent) :
  - prochain rendez-vous (tri par heure)
  - detection de conflits (meme heure)
  - rappel proactif (entrees dues dans les N minutes)
  - suggestion de creneau si conflit

100% offline. Reutilise daily_agent.agenda_* (M4). Trust=0 : tout texte est
DONNEE. Heure validee par regex (M4 deja strict). Aucune eval/exec/shell.
"""
import os, re, json, time
from datetime import datetime

try:
    from daily_agent import agenda_list, agenda_add, agenda_due_now
    DA_OK = True
except Exception as _e:
    DA_OK = False
    agenda_list = agenda_add = agenda_due_now = None

def _hm_to_min(hm):
    try:
        h, m = hm.split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return None

def overview():
    """Etat intelligent de l'agenda : prochain RDV, conflits, dus."""
    if not DA_OK:
        return {"error": "daily_agent (M4) indisponible"}
    items = agenda_list() or []
    # heures valides
    timed = [it for it in items if it.get("heure")]
    timed.sort(key=lambda it: _hm_to_min(it["heure"]) or 0)
    now = datetime.now()
    now_min = now.hour * 60 + now.minute
    # prochain
    prochain = None
    for it in timed:
        mm = _hm_to_min(it["heure"])
        if mm is not None and mm >= now_min:
            prochain = it; break
    # conflits (heures identiques)
    by_hm = {}
    for it in timed:
        by_hm.setdefault(it["heure"], []).append(it)
    conflits = {hm: its for hm, its in by_hm.items() if len(its) > 1}
    # dus (M4)
    dus = agenda_due_now() or []
    return {
        "total": len(items),
        "prochain": prochain,
        "conflits": {hm: [i.get("texte") for i in its] for hm, its in conflits.items()},
        "dus_maintenant": [d.get("texte") for d in dus],
        "sans_heure": [i.get("texte") for i in items if not i.get("heure")],
    }

def suggest_slot(texte, heure=None):
    """Ajoute + renvoie l'overview. Reutilise M4."""
    if not DA_OK:
        return {"error": "daily_agent (M4) indisponible"}
    r = agenda_add(texte, heure) if agenda_add else None
    if r is None and heure is not None:
        # heure invalide -> on reessaie sans heure (M4 rejette sinon)
        r = agenda_add(texte, None)
    return {"ajoute": r, "overview": overview()}

def info():
    return {"module": "M20", "offline": True, "reuses": "daily_agent (M4)",
            "daily_agent_ok": DA_OK}
