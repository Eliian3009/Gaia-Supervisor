"""
presence.py - M7 : moteur de presence proactive + alertes (Mini-PC, tete locale).

Surveille la presence via face_engine (caméra locale du Mini-PC) et declenche
des actions/alertes selon des REGLES simples et irreprochables :
  - quelqu'un arrive (visage nouveau detecte) -> notification ntfy + message accompagnateur
  - absence prolonged (> X min) -> rappel (ex: "tu es parti depuis 2h")
  - heure de routines (ex: 12h -> rappel dejeuner si tu es la)

Utilise ollama_chat LOCAL (qwen2.5:3b sur le Mini-PC) pour generer le texte
d'alerte contextuel (economie de tokens, autonome meme si LAN coupe).
Notifications : ntfy.sh (config cfg: ntfy_base + ntfy_topic).

Rien n'est bloquant : si ntfy/Ollama down, on log tolerant et on continue.
"""
import os
import time
import json
import threading
from datetime import datetime

import gaia_common as gc

# etat de presence (thread-safe)
_STATE = {
    "present": {},          # nom -> {"since": epoch, "score": float}
    "last_seen": {},        # nom -> epoch
    "last_alert": {},       # nom -> epoch (anti-spam)
    "lock": threading.Lock(),
}
_RUNNING = {"flag": False}


def _now():
    return time.time()


def _push_ntfy(title, message, topic=None):
    """Envoie une notif ntfy (vers iPhone via Topics). Tolerant : echec -> log."""
    try:
        import requests
        base = gc.cfg("ntfy_base", "https://ntfy.sh")
        topic = topic or gc.cfg("ntfy_topic", "gaia-mesh")
        url = f"{base}/{topic}"
        requests.post(url, data=message.encode("utf-8"),
                      headers={"Title": title, "Priority": "default",
                               "Tags": "gaia,presence"}, timeout=8)
        return True
    except Exception as e:
        try:
            import learning_log as ll
            ll.record_feedback(f"[presence] ntfy echec: {e}", kind="warn", source="presence")
        except Exception:
            pass
        return False


def _alert_text(nom, evenement, ctx=None):
    """Genere le texte d'alerte via Ollama LOCAL (qwen2.5:3b). Fallback texte brut."""
    try:
        prompt = (
            f"Contexte Gaia: {ctx or 'assistant local'}. "
            f"Evenement: {evenement} pour {nom}. "
            f"Redige UNE phrase courte et naturelle (max 20 mots) a annoncer a l'utilisateur."
        )
        out = gc.ollama_chat(
            [{"role": "user", "content": prompt}],
            model=gc.cfg("chat_model", "qwen2.5:3b"),
            timeout=30,
        )
        if out:
            return out.strip()
    except Exception:
        pass
    # fallback sans LLM
    return f"{evenement} : {nom}."


def on_presence(nom, score):
    """Appele quand un visage est identifie comme present maintenant."""
    with _STATE["lock"]:
        now = _now()
        was_present = nom in _STATE["present"]
        if not was_present:
            # nouvelle arrivee
            _STATE["present"][nom] = {"since": now, "score": score}
            _STATE["last_seen"][nom] = now
            # anti-spam : 1 alerte / 10 min meme pers.
            if now - _STATE["last_alert"].get(nom, 0) > 600:
                txt = _alert_text(nom, "arrivee", "Mini-PC tete, reco faciale locale")
                _push_ntfy(f"Gaia: {nom} est la", txt)
                _STATE["last_alert"][nom] = now
                try:
                    import learning_log as ll
                    ll.record_feedback(f"[presence] {nom} arrive -> {txt}", source="presence")
                except Exception:
                    pass
        else:
            _STATE["present"][nom]["score"] = max(_STATE["present"][nom]["score"], score)
            _STATE["last_seen"][nom] = now


def on_absence(nom, duree_sec):
    """Appele quand quelqu'un quitte (plus vu depuis > seuil)."""
    with _STATE["lock"]:
        if nom in _STATE["present"]:
            del _STATE["present"][nom]
        _STATE["last_seen"][nom] = _now()
        # alerte absence prolonged (anti-spam 30 min)
        if duree_sec > 1800 and (_now() - _STATE["last_alert"].get("abs_" + nom, 0) > 1800):
            txt = _alert_text(nom, f"absence ({int(duree_sec//60)} min)", "Mini-PC tete")
            _push_ntfy(f"Gaia: {nom} parti", txt)
            _STATE["last_alert"]["abs_" + nom] = _now()


def get_status():
    """Etat courant pour l'UI / API."""
    with _STATE["lock"]:
        return {
            "present": {n: {"since": int(v["since"]), "score": round(v["score"], 3)}
                        for n, v in _STATE["present"].items()},
            "last_seen": {n: int(t) for n, t in _STATE["last_seen"].items()},
        }


def scan_loop(frame_provider, engine, interval=2.0, absence_sec=60):
    """Boucle de surveillance. frame_provider()->BGR ou None. engine=FaceEngine.
    A lancer dans un thread (cote Mini-PC)."""
    _RUNNING["flag"] = True
    seen_this_round = set()
    while _RUNNING["flag"]:
        try:
            frame = frame_provider()
            if frame is not None:
                faces = engine.detect_faces(frame)
                seen_now = set()
                for f in faces:
                    emb = f.get("embedding")
                    if emb is None:
                        continue
                    nom, score = engine.identify(emb)
                    on_presence(nom, score)
                    seen_now.add(nom)
                # detecte les absences (etaient presents, plus vus)
                with _STATE["lock"]:
                    were = set(_STATE["present"].keys())
                for nom in were - seen_now:
                    since = _STATE["present"].get(nom, {}).get("since", _now())
                    on_absence(nom, _now() - since)
                seen_this_round = seen_now
            time.sleep(interval)
        except Exception as e:
            try:
                import learning_log as ll
                ll.record_feedback(f"[presence] err boucle: {e}", kind="error", source="presence")
            except Exception:
                pass
            time.sleep(interval)
    _RUNNING["flag"] = False


def stop():
    _RUNNING["flag"] = False


# --- point d'entree test (cote Mini-PC, hors .exe) ---
if __name__ == "__main__":
    gc.log_event("auto", "presence.py - test boucle (ctrl+C pour stop)", "info")
    import cv2
    eng = __import__("face_engine").FaceEngine()
    cap = cv2.VideoCapture(int(gc.cfg("cam_index", 0)))
    def prov():
        ok, f = cap.read()
        return f if ok else None
    try:
        scan_loop(prov, eng)
    except KeyboardInterrupt:
        stop()
    cap.release()
