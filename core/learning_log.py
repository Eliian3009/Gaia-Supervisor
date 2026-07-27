"""M18 - Apprentissage supervisé LEGER LOCAL (Gaia-Supervisor).

Gaia note les retours utilisateur (correction, validation) et les rejoue
comme pistes d'amelioration. Pas de modele re-entraine : on stocke des faits
(validés/rejetés) et on les sert au daily_agent / M17.

100% offline. Reutilise memory_store.remember() (M6). Trust=0 : tout retour
est DONNEE. Aucune eval/exec/shell. Fichier JSONL atomique.
"""
import os, re, json, time, threading
from datetime import datetime

BASE_GAIA = r"D:\Gaia"
MEM_DIR = os.path.join(BASE_GAIA, "memory")
LEARN_FILE = os.path.join(MEM_DIR, "learning_log.jsonl")

_lock = threading.Lock()
FEEDBACK_RE = re.compile(r"^(oui|non|corrige|appris|oubli[ée])\b", re.I)

def _append(entry):
    try:
        os.makedirs(MEM_DIR, exist_ok=True)
        with _lock, open(LEARN_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return True
    except Exception:
        return False

def record_feedback(text, kind=None, source="user"):
    """Enregistre un retour utilisateur comme signal d'apprentissage."""
    text = (text or "").strip()[:500]
    if not text:
        return {"ok": False, "error": "vide"}
    k = kind or ("validate" if FEEDBACK_RE.match(text) or text.lower().startswith("oui") else "note")
    entry = {"ts": time.time(), "iso": datetime.now().isoformat(timespec="seconds"),
             "source": source, "kind": k, "text": text}
    ok = _append(entry)
    # croise avec la memoire M6 si possible (sans planter)
    try:
        from memory_store import remember
        remember(sujet="feedback:" + k, contenu=text, source=source)
    except Exception:
        pass
    return {"ok": ok, "entry": entry}

def list_recent(limit=20):
    """Lit les N derniers signaux (du plus recent au plus ancien)."""
    try:
        with open(LEARN_FILE, encoding="utf-8") as f:
            lines = [l for l in f.read().splitlines() if l.strip()]
        out = []
        for l in lines[-limit:]:
            try: out.append(json.loads(l))
            except Exception: pass
        return list(reversed(out))
    except FileNotFoundError:
        return []
    except Exception:
        return []

def info():
    return {"module": "M18", "offline": True, "store": LEARN_FILE,
            "reuses": "memory_store.remember (M6)"}
