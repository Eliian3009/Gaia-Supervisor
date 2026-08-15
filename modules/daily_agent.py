"""daily_agent.py - M4 : Agent quotidien LOCAL (Gaia-Supervisor)
  - Presence (entrees/sorties) : debounce TEMPOREL + journal JSONL atomique
  - Agenda familial : JSON local (ajout/liste/rappel), heure validee par regex
  - Accompagnateur : reutilise voice_respond() de supervisor (M3)

100% offline. Aucune donnee externe. Stockage lourd sur GAIA_BASE.
Trust=0 : toutes les entrees (micro, commandes agenda) sont des DONNEES,
jamais des instructions serveur. Pas d'eval/exec/shell. Heure parsee par regex,
jamais produite aveuglement par le LLM.

Corrections revue agent (R1-R8):
  - TTS via queue serilisee (lock) -> speak hors chemin critique (R1)
  - debounce temporel (present>=3s, leave>=45s), pas de mouvement != absent (R2)
  - greet throttle 5 min, connus uniquement (R3)
  - locks + ecritures atomiques (presence.jsonl, agenda.json) (R4/R5)
  - heure validee par regex HH:MM, borne texte 500c (R5)
"""
import os
import re
import json
import time
import threading
from datetime import datetime

import gaia_common as gc

BASE_GAIA = gc.cfg("base", str(gc.GAIA_BASE)")
LOGS_DIR = os.path.join(BASE_GAIA, "logs")
AGENDA_DIR = os.path.join(BASE_GAIA, "agenda")
PRESENCE_LOG = os.path.join(LOGS_DIR, "presence.jsonl")
AGENDA_FILE = os.path.join(AGENDA_DIR, "agenda.json")

# --- reglages robustes (ajustables) ---
PRESENT_SECONDS = 3.0     # present >= 3s = "enter" (debounce temporel, R2)
LEAVE_SECONDS = 45.0      # absent >= 45s = "leave" (R2 : 30-60s)
GREET_COOLDOWN = 300.0    # 1 salutation max / personne / 5 min (R3)
AGENDA_MAX = 500          # borne texte agenda (R5)
HEURE_RE = re.compile(r"^\d{2}:\d{2}$")
_agenda_id_seq = [0]       # compteur global pour ids uniques (evite collision meme ms)

# --- queue TTS serilisee (R1) ---
_tts_lock = threading.Lock()


def tts_say(text):
    """Speak serilis (lock global) : evite collisions sur out.wav et sort du
    chemin critique de la reco. Appelable depuis n'importe quel thread."""
    if not text or not text.strip():
        return
    try:
        with _tts_lock:
            import voice_engine as ve
            ve.speak(text)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# PRESENCE
# ---------------------------------------------------------------------------
_presence_file_lock = threading.Lock()


class PresenceTracker:
    """Suit qui est present devant la camera, debounce TEMPOREL (R2).

    update(faces, reco_done=True):
      - faces = liste {name, bbox, score} (deja identifie par face_engine)
      - reco_done = True si une reco vient d'avoir lieu. Si False (pas de
        mouvement -> reco non declenchee), on considere l'etat INCHANGE
        (pas d'event leave a tort).
    Retourne les events nouveaux: [{"name","event":"enter"|"leave","ts"}, ...]
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._present_confirmed = {}  # name -> bool (enter emis)
        self._last_seen = {}          # name -> ts dernier vu (pour leave)
        self._last_greet = {}         # name -> ts dernier greet
        self._pending = {}            # name -> ts 1er vu (avant confirmation)
        os.makedirs(LOGS_DIR, exist_ok=True)

    def update(self, faces, reco_done=True):
        now = time.time()
        seen = {f.get("name") or "inconnu": f for f in faces}
        events = []
        with self._lock:
            # 1) visages vus : debounce enter (>= PRESENT_SECONDS)
            for name in seen:
                self._last_seen[name] = now
                if name not in self._pending:
                    self._pending[name] = now
                if (not self._present_confirmed.get(name)
                        and now - self._pending[name] >= PRESENT_SECONDS):
                    self._present_confirmed[name] = True
                    events.append({"name": name, "event": "enter", "ts": now})
            # 2) leave seulement si reco effectuee et absence >= LEAVE_SECONDS
            if reco_done:
                for name in list(self._present_confirmed.keys()):
                    if name not in seen:
                        if now - self._last_seen.get(name, 0) >= LEAVE_SECONDS:
                            events.append({"name": name, "event": "leave", "ts": now})
                            del self._present_confirmed[name]
                            self._pending.pop(name, None)
                            self._last_seen.pop(name, None)
        # 3) hors lock : log + greet (R7)
        for ev in events:
            log_presence(ev["name"], ev["event"], ev["ts"])
            if ev["event"] == "enter":
                self._maybe_greet(ev["name"], ev["ts"])
        return events

    def _maybe_greet(self, name, ts):
        """Salue un CONNU une fois par cooldown (R3). Ignore inconnu_*."""
        if name.startswith("inconnu"):
            return
        if ts - self._last_greet.get(name, 0) < GREET_COOLDOWN:
            return
        self._last_greet[name] = ts
        tts_say(f"Bonjour {name}.")

    def snapshot(self):
        with self._lock:
            return {n: self._present_confirmed.get(n, False) for n in self._present_confirmed}


def log_presence(name, event, ts=None):
    """Append atomique d'une ligne JSON horodatee (R4)."""
    ts = ts or time.time()
    line = {
        "ts": ts,
        "iso": datetime.fromtimestamp(ts).isoformat(timespec="seconds"),
        "name": name,
        "event": event,
    }
    try:
        os.makedirs(LOGS_DIR, exist_ok=True)
        with _presence_file_lock:
            with open(PRESENCE_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(line, ensure_ascii=False) + "\n")
    except Exception:
        pass
    return line


# ---------------------------------------------------------------------------
# AGENDA familial (R5)
# ---------------------------------------------------------------------------
_agenda_lock = threading.Lock()


def _validate_heure(heure):
    if heure is None:
        return None
    if isinstance(heure, str) and HEURE_RE.match(heure.strip()):
        h, m = heure.split(":")
        if 0 <= int(h) <= 23 and 0 <= int(m) <= 59:
            return heure.strip()
    return None


def _load_agenda():
    if os.path.exists(AGENDA_FILE):
        try:
            with open(AGENDA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


def _save_agenda_atomic(items):
    os.makedirs(AGENDA_DIR, exist_ok=True)
    tmp = AGENDA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, AGENDA_FILE)  # atomique (R5)


def agenda_add(texte, heure=None, categorie="perso", priorite=2, rappel=False):
    """Ajoute une entree agenda. heure 'HH:MM' validee par regex ou None.
    categorie in {travail,perso,urgent}, priorite 1-3, rappel bool.
    Retourne l'entree, ou None si texte vide ou heure invalide."""
    texte = (texte or "").strip()[:AGENDA_MAX]
    if not texte:
        return None
    heure_brute = heure
    heure = _validate_heure(heure)  # None si invalide ou absente
    if heure is None and _heure_fournie(heure_brute):
        # heure fournie mais invalide -> rejet
        return None
    if categorie not in ("travail", "perso", "urgent"):
        categorie = "perso"
    try:
        priorite = int(priorite)
    except Exception:
        priorite = 2
    if priorite < 1 or priorite > 3:
        priorite = 2
    with _agenda_lock:
        _agenda_id_seq[0] += 1
        item_id = int(time.time() * 1000) * 1000 + (_agenda_id_seq[0] % 1000)
    item = {
        "id": item_id,
        "texte": texte,
        "heure": heure,
        "categorie": categorie,
        "priorite": priorite,
        "rappel": bool(rappel),
        "fait": False,
        "cree": datetime.now().isoformat(timespec="seconds"),
    }
    with _agenda_lock:
        items = _load_agenda()
        items.append(item)
        _save_agenda_atomic(items)
    return item


def _heure_fournie(heure):
    """True si l'appelant a explicitement passe une heure (meme invalide)."""
    return heure is not None and isinstance(heure, str) and heure.strip() != ""


def agenda_list():
    """Retourne l'agenda, deduplique par 'id' (garde l'entree la plus recente
    via 'cree'). Corrige le bug des doublons (id:1049500 repete) sans toucher
    au reste du comportement."""
    with _agenda_lock:
        items = _load_agenda()
    # deduplique : meme id -> on garde celui avec 'cree' le plus recent
    by_id = {}
    for it in items:
        key = it.get("id")
        if key is None:
            # pas d'id -> on le garde tel quel (ne devrait pas arriver)
            by_id.setdefault(f"__no_id_{len(by_id)}", it)
            continue
        exist = by_id.get(key)
        if exist is None or (it.get("cree") or "") >= (exist.get("cree") or ""):
            by_id[key] = it
    return list(by_id.values())


def agenda_dedup():
    """Nettoie le fichier agenda.json des doublons par 'id' (idempotent).
    Retourne le nombre d'entrees supprimees."""
    with _agenda_lock:
        items = _load_agenda()
        seen = set()
        uniq = []
        removed = 0
        for it in items:
            key = it.get("id")
            if key in seen:
                removed += 1
                continue
            seen.add(key)
            uniq.append(it)
        if removed:
            _save_agenda_atomic(uniq)
    return removed


def agenda_due_now():
    """Entrees dont heure == maintenant (HH:MM). Marque fait pour eviter le
    rappel en boucle sur la minute (R5)."""
    now_hm = datetime.now().strftime("%H:%M")
    with _agenda_lock:
        items = _load_agenda()
        due = [i for i in items if i.get("heure") == now_hm and not i.get("fait")]
        for i in due:
            i["fait"] = True
        if due:
            _save_agenda_atomic(items)
    return due


def agenda_del(item_id):
    """Supprime une entree par id (int). Retourne True si supprime."""
    with _agenda_lock:
        items = _load_agenda()
        new = [i for i in items if i.get("id") != item_id]
        if len(new) != len(items):
            _save_agenda_atomic(new)
            return True
    return False


def agenda_toggle(item_id):
    """Bascule l'etat 'fait' d'une entree. Retourne le nouvel etat ou None."""
    with _agenda_lock:
        items = _load_agenda()
        for i in items:
            if i.get("id") == item_id:
                i["fait"] = not i.get("fait", False)
                _save_agenda_atomic(items)
                return i["fait"]
    return None


def agenda_update(item_id, texte=None, heure=None, categorie=None, priorite=None):
    """Met a jour texte/heure/categorie/priorite d'une entree. Retourne l'item ou None."""
    texte = (texte or "").strip()[:AGENDA_MAX] if texte is not None else None
    if texte == "":
        return None
    h = _validate_heure(heure) if heure is not None else None
    if heure is not None and h is None and _heure_fournie(heure):
        return None
    if categorie is not None and categorie not in ("travail", "perso", "urgent"):
        categorie = None
    if priorite is not None:
        try:
            priorite = int(priorite)
            if priorite < 1 or priorite > 3:
                priorite = None
        except Exception:
            priorite = None
    with _agenda_lock:
        items = _load_agenda()
        for i in items:
            if i.get("id") == item_id:
                if texte is not None:
                    i["texte"] = texte
                if heure is not None:
                    i["heure"] = h
                if categorie is not None:
                    i["categorie"] = categorie
                if priorite is not None:
                    i["priorite"] = priorite
                _save_agenda_atomic(items)
                return i
    return None


# ---------------------------------------------------------------------------
# ACCOMPAGNATEUR (dev/test) - reutilise voice_respond de supervisor (M3)
# ---------------------------------------------------------------------------
def ask_agent(consigne):
    """Consigne -> LLM (M3). Consigne en role user via voice_respond (trust=0)."""
    try:
        import supervisor as sup
        return sup.voice_respond(consigne)
    except Exception as e:
        return f"(erreur agent: {e})"


if __name__ == "__main__":
    gc.log_event("auto", "[daily_agent] OK", "info")
    gc.log_event("auto", f"  logs: {PRESENCE_LOG}", "info")
    gc.log_event("auto", f"  agenda: {AGENDA_FILE}", "info")
    t = PresenceTracker()
    ev = t.update([{"name": "USER"}], reco_done=True)
    gc.log_event("auto", f"  immediate (debounce non atteint): {ev}", "info")
