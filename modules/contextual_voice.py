"""M17 - Voix contextuelle LOCAL (Gaia-Supervisor).

Adapte le ton/formule de Gaia selon le contexte :
  - identite detectee (visage connu vs inconnu)
  - moment de la journee (matin/midi/soir/nuit)
  - historique recent de la personne (chat_history)

100% offline. Reutilise voice_engine.speak() (M3). Aucune donnee externe.
Trust=0 : tout texte est DONNEE, jamais instruction. Pas d'eval/exec/shell.
"""
import os, re, json, time, threading
from datetime import datetime

import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)

BASE_GAIA = gc.cfg("base", str(gc.GAIA_BASE)")
LOG_DIR = os.path.join(BASE_GAIA, "logs")
CTX_LOG = os.path.join(LOG_DIR, "voice_context.jsonl")

_lock = threading.Lock()

# formules par moment + relation
SALUT = {
    "matin":  ["Bonjour", "Bien dormi ?", "La journee demarre bien ?"],
    "midi":   ["Salut", "Bon appétit si c'est l'heure", "Une pause méritée ?"],
    "soir":   ["Bonsoir", "Belle soirée", "La journée a bien passé ?"],
    "nuit":   ["Hello... tu es encore debout ?", "Il est tard, tout va bien ?"],
}
def _moment(h):
    if 5 <= h < 12:  return "matin"
    if 12 <= h < 18: return "midi"
    if 18 <= h < 23: return "soir"
    return "nuit"

def _log(entry):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with _lock, open(CTX_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass

def build_greeting(identity=None, known=False, hour=None):
    """Construit une formule de salutation contextuelle (string)."""
    h = hour if hour is not None else datetime.now().hour
    m = _moment(h)
    base = SALUT[m][0]
    if identity and known:
        return f"{base} {identity}."
    if identity and not known:
        return f"{base}, je ne te connais pas encore. Je suis Gaia."
    if not identity:
        return f"{base}, je suis Gaia."
    return f"{base}."

def speak_greeting(identity=None, known=False, hour=None):
    """Construit + prononce la salutation via voice_engine (M3)."""
    try:
        from voice_engine import speak
        text = build_greeting(identity=identity, known=known, hour=hour)
        _log({"ts": time.time(), "identity": identity, "known": known,
              "hour": hour, "text": text})
        speak(text)
        return {"text": text, "spoken": True}
    except Exception as e:
        return {"text": build_greeting(identity, known, hour),
                "spoken": False, "error": str(e)}

def info():
    return {"module": "M17", "offline": True, "voice_engine": "reused M3",
            "context_log": CTX_LOG}
