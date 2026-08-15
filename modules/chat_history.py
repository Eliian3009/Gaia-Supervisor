"""chat_history.py - M14 : historique conversationnel persistant (Gaia).

Chaque individu identifie (visage) a son propre journal de conversation dans
D:\\Gaia\\memory\\chat\\<identite>.jsonl. Les tours sont {ts, role, text}.
Permet a Gaia d'avoir une continuite : elle se rappelle les echanges passes
avec chaque personne. 100% offline, aucune donnee externe.

Si l'identite est inconnue, on utilise 'invite'.
"""
import os
import json
import time
from datetime import datetime

import gaia_common as gc  # NORME: tout chemin passe par gc.cfg (aucun en dur)

BASE_GAIA = gc.cfg("base", str(gc.GAIA_BASE)")
CHAT_DIR = os.path.join(BASE_GAIA, "memory", "chat")


def _path(who):
    safe = "".join(c for c in (who or "invite") if c.isalnum() or c in "-_").strip() or "invite"
    return os.path.join(CHAT_DIR, safe + ".jsonl")


def append(who, role, text):
    """Ajoute un tour (role: 'user'|'gaia'). Retourne l'entree creee."""
    who = who or "invite"
    text = (text or "").strip()
    if not text:
        return None
    entry = {"ts": datetime.now().isoformat(timespec="seconds"),
             "role": role, "text": text}
    os.makedirs(CHAT_DIR, exist_ok=True)
    with open(_path(who), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def history(who, limit=50):
    """Lit les 'limit' derniers tours de 'who'."""
    p = _path(who)
    out = []
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            out.append(json.loads(line))
                        except Exception:
                            pass
        except Exception:
            pass
    return out[-max(1, min(500, int(limit))):]


def people():
    """Liste les identites ayant un historique."""
    if not os.path.isdir(CHAT_DIR):
        return []
    return [fn[:-6] for fn in os.listdir(CHAT_DIR) if fn.endswith(".jsonl")]
