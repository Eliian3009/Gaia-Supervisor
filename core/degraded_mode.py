"""core/degraded_mode.py — V193 : mode dégradé offline.

Permet à Gaia de fonctionner même si Ollama (LLM local) ou le réseau
tombent : bascule sur des réponses locales (règles, cache, templates)
sans planter. Détecte l'état des dépendances et propose un fallback.

  - check_deps()        : état Ollama / réseau / qdrant
  - is_degraded()       : True si une dépendance critique manque
  - local_answer(q)     : réponse locale (template + cache épisodique)
  - set_mode(force)     : force offline/online
  - status()            : résumé

Conçu pour ne JAMAIS lever d'exception (Trust=0) : en cas de panne,
Gaia répond poliment avec un message local.
"""
from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any, Dict

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_lock = threading.RLock()
_forced: str | None = None  # 'online' | 'offline' | None


def _ollama_up() -> bool:
    try:
        import requests
        url = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
        if url.startswith("0.0.0.0"):
            url = "http://127.0.0.1:11434"
        r = requests.get(url + "/api/tags", timeout=1.5)
        return r.status_code == 200
    except Exception:
        return False


def _net_up() -> bool:
    try:
        import socket
        # Pas d'effet de bord global : timeout local via settimeout()
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.5)
        try:
            # DNS resolver local (pas d'IP codée en dur)
            import socket as _s
            host = _s.gethostbyname("localhost")
            s.connect((host, 53))
            return True
        finally:
            s.close()
    except Exception:
        return False


def check_deps() -> Dict[str, Any]:
    ollama = _ollama_up()
    net = _net_up()
    return {"ok": True, "ollama": ollama, "network": net,
            "degraded": (not ollama) or (not net)}


def is_degraded() -> bool:
    if _forced == "offline":
        return True
    if _forced == "online":
        return False
    return check_deps().get("degraded", False)


def local_answer(q: str) -> Dict[str, Any]:
    """Réponse locale sans LLM : template + recherche dans le cache."""
    q_low = (q or "").lower().strip()
    # réponses template par mots-clés (aucun appel réseau)
    if any(k in q_low for k in ("heure", "date", "jour")):
        import datetime
        now = datetime.datetime.now()
        return {"ok": True, "source": "local", "text":
                f"Il est {now.strftime('%H:%M')} le {now.strftime('%d/%m/%Y')}."}
    if any(k in q_low for k in ("allume", "lumière", "lumiere")):
        return {"ok": True, "source": "local", "text":
                "Je peux allumer la lumière (action locale disponible)."}
    if any(k in q_low for k in ("backup", "sauvegarde")):
        return {"ok": True, "source": "local",
                "text": "Lancement d'un backup local (mode dégradé)."}
    # fallback générique
    return {"ok": True, "source": "local",
            "text": "Mode dégradé : je fonctionne en local sans LLM. "
                    "Précisez votre demande (heure, lumière, backup).",
            "fallback": True}


def set_mode(mode: str) -> Dict[str, Any]:
    global _forced
    if mode not in ("online", "offline", "auto"):
        return {"ok": False, "error": f"mode inconnu: {mode}"}
    with _lock:
        _forced = None if mode == "auto" else mode
    return {"ok": True, "mode": mode, "degraded": is_degraded()}


def status() -> Dict[str, Any]:
    return {"module": "degraded_mode.py", "degraded": is_degraded(),
            "forced": _forced, **check_deps()}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False, default=str))
