"""M5 - Domotique LOCAL (Gaia-Supervisor).

Abstraction domotique offline-first :
  - si gc.cfg("base", str(gc.GAIA_BASE)").json configure un controleur (Home Assistant
    via REST/long-lived token), on interroge ses etats/actions
  - sinon : stub offline (liste vide, actions rejetees proprement)
  - jamais de dependance cloud, jamais d'eval/exec/shell

Trust=0 : toute commande est DONNEE validee (entity_id par regex).
"""
import os, re, json, time, threading

import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)

BASE_GAIA = gc.cfg("base", str(gc.GAIA_BASE)")
CFG = os.path.join(BASE_GAIA, "config", "domotic.json")
CACHE = os.path.join(BASE_GAIA, "config", "domotic_cache.json")

_lock = threading.Lock()
_ENTITY_RE = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")

def _load_cfg():
    try:
        with open(CFG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _save_cache(devices):
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with _lock, open(CACHE, "w", encoding="utf-8") as f:
            json.dump({"ts": time.time(), "devices": devices}, f, ensure_ascii=False)
    except Exception:
        pass

def configured():
    c = _load_cfg()
    return bool(c.get("url") and c.get("token"))

def list_devices():
    """Liste les appareils domotiques (depuis cache local, offline)."""
    try:
        if os.path.exists(CACHE):
            with open(CACHE, encoding="utf-8") as f:
                d = json.load(f)
            return {"configured": configured(), "devices": d.get("devices", []),
                    "cached_at": d.get("ts")}
    except Exception:
        pass
    return {"configured": configured(), "devices": [],
            "note": "pas de cache - controleur non configure ou hors-ligne"}

def toggle(entity_id, state=None):
    """Bascule/definit l'etat d'un appareil. entity_id valide par regex.
    Reellement applique SEULEMENT si un controleur est configure (sinon stub)."""
    if not _ENTITY_RE.match(entity_id or ""):
        return {"ok": False, "error": "entity_id invalide"}
    c = _load_cfg()
    if not (c.get("url") and c.get("token")):
        # stub offline : on note l'intention, on n'applique pas
        return {"ok": True, "applied": False,
                "stub": True, "entity_id": entity_id, "state": state,
                "note": "controleur domotique non configure (offline)"}
    # controleur configure -> appel REST HA (hors chemin critique, try/except)
    try:
        import requests
        url = c["url"].rstrip("/") + "/api/states/" + entity_id
        hd = {"Authorization": "Bearer " + c["token"],
              "Content-Type": "application/json"}
        if state is not None:
            r = requests.post(url, headers=hd,
                              json={"state": state}, timeout=8)
        else:
            cur = requests.get(url, headers=hd, timeout=8).json()
            new = "off" if cur.get("state") == "on" else "on"
            r = requests.post(url, headers=hd, json={"state": new}, timeout=8)
        return {"ok": True, "applied": True, "entity_id": entity_id,
                "status_code": r.status_code}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def info():
    return {"module": "M5", "offline": True, "configured": configured(),
            "config_path": CFG, "note": "Home Assistant via REST si configure"}
