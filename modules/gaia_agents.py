"""
gaia_agents.py - Coordinateur multi-agent de Gaia (P5).
5 agents specialises qui reutilisent 100% des modules existants :
  - cyber     : network_devices (scan intrusif, identify, whitelist)
  - vision    : face_engine (reconnaissance faciale)
  - domotique : domotic (Home Assistant)
  - agenda    : daily_agent (add/del/toggle/list)
  - voice     : voice_engine (stt/tts) + synthesis locale

Routeur d'intention : nemotron-nano:9b (local, gratuit) classe la requete
utilisateur -> agent + action. Fallback heuristique (mots-cles) si nemotron
indisponible (Trust=0, offline).

Apprentissage : chaque interaction est journalisee via learning_log, et la
qualite des reponses RAG via rag_judge.

Usage :
  from gaia_agents import AgentCoordinator
  coord = AgentCoordinator()
  r = coord.route("scan le reseau et dis-moi les intrus")
  # r = {"agent": "cyber", "action": "scan", "result": {...}, "confidence": 0.9}
"""
import os, sys, json, time, re, threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc  # NORME: ollama_base depuis config unique

OLLAMA_CHAT = f"{gc.cfg('ollama_base', 'http://127.0.0.1:11434')}/api/chat"  # NORME: respecte ollama_base
NEMOTRON = "nemotron-nano:9b"

# --- imports des modules existants (tolérants) ---
try:
    import network_devices as nd
    ND_OK = True
except Exception:
    nd = None; ND_OK = False
try:
    import face_engine as fe
    FE_OK = True
except Exception:
    fe = None; FE_OK = False
try:
    import domotic as dom
    DOM_OK = True
except Exception:
    dom = None; DOM_OK = False
try:
    import daily_agent as da
    DA_OK = True
except Exception:
    da = None; DA_OK = False
try:
    import voice_engine as ve
    VE_OK = True
except Exception:
    ve = None; VE_OK = False
try:
    import learning_log as ll
    LL_OK = True
except Exception:
    ll = None; LL_OK = False
try:
    import rag_judge as rj
    RJ_OK = True
except Exception:
    rj = None; RJ_OK = False
try:
    import gaia_dreams as gd
    GD_OK = True
except Exception:
    gd = None; GD_OK = False

# --- heuristique mots-cles (fallback si nemotron HS) ---
KEYWORDS = {
    "cyber": ["reseau", "scan", "intrus", "wifi", "ip", "mac", "peripherique", "connexion"],
    "vision": ["visage", "cam", "facial", "reconnais", "personne", "photo"],
    "domotique": ["lampe", "lumiere", "maison", "domotique", "home assistant", "tele"],
    "agenda": ["rappel", "alarme", "rendez", "agenda", "reunion", "tache", "ajoute", "supprime"],
    "voice": ["parle", "dis", "vocal", "micro", "ecoute", "repond vocalement"],
    "dream": ["reve", "rever", "songe", "intuition", "premonition", "medite", "pense a moi", "parle de toi"],
}


def _route_heuristic(text: str) -> str:
    t = text.lower()
    scores = {k: sum(1 for kw in v if kw in t) for k, v in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "agenda"


def _route_nemotron(text: str) -> str:
    """Classifie l'intention via nemotron local. Retourne un agent ou ''."""
    try:
        import requests
        sys_p = ("Tu es le routeur d'intention de Gaia. Classes la requete dans "
                 "EXACTEMENT un de ces 5 agents: cyber, vision, domotique, agenda, "
                 "voice. Reponds UNIQUEMENT par le nom de l'agent, sans ponctuation.")
        r = requests.post(OLLAMA_CHAT, json={
            "model": NEMOTRON,
            "messages": [{"role": "system", "content": sys_p},
                         {"role": "user", "content": text[:500]}],
            "stream": False, "options": {"num_ctx": 1024}}, timeout=40)
        out = r.json().get("message", {}).get("content", "").strip().lower()
        for a in ("cyber", "vision", "domotique", "agenda", "voice"):
            if a in out:
                return a
    except Exception:
        pass
    return ""


class AgentCoordinator:
    """Orchestre les 5 agents. Route la requete, execute l'action, apprend."""

    def __init__(self):
        self.lock = threading.Lock()

    def _agent_cyber(self, text):
        if not ND_OK:
            return {"ok": False, "error": "network_devices indisponible"}
        if any(w in text.lower() for w in ("intrus", "scan", "peripherique", "qui")):
            d = nd.intrusions()
            return {"ok": True, "action": "intrusions", "result": {
                "connectes": d.get("total_connected"),
                "connus": d.get("known_count"),
                "inconnus": d.get("unknown_count")}}
        if "wifi" in text.lower():
            return {"ok": True, "action": "wifi_status", "result": nd.wifi_status()}
        return {"ok": True, "action": "scan", "result": nd.scan()}

    def _agent_vision(self, text):
        if not FE_OK:
            return {"ok": False, "error": "face_engine indisponible"}
        eng = fe.get_engine()
        known = eng.list_known() if hasattr(eng, "list_known") else []
        return {"ok": True, "action": "list_known", "result": {"visages": known}}

    def _agent_domotique(self, text):
        if not DOM_OK:
            return {"ok": False, "error": "domotic indisponible (config requise)"}
        if "allume" in text.lower() or "activate" in text.lower():
            r = dom.set_state(entity="light", state="on") if hasattr(dom, "set_state") else {}
            return {"ok": True, "action": "on", "result": r}
        return {"ok": True, "action": "status", "result": dom.status() if hasattr(dom, "status") else {}}

    def _agent_agenda(self, text):
        if not DA_OK:
            return {"ok": False, "error": "daily_agent indisponible"}
        if any(w in text.lower() for w in ("liste", "affiche", "quoi", "rappel")):
            return {"ok": True, "action": "list", "result": da.agenda_list()}
        m = re.search(r"(\d{1,2})[h:](\d{2})", text)
        heure = f"{int(m.group(1)):02d}:{m.group(2)}" if m else None
        item = da.agenda_add(text, heure)
        return {"ok": True, "action": "add", "result": item}

    def _agent_voice(self, text):
        if not VE_OK:
            return {"ok": False, "error": "voice_engine indisponible"}
        reply = f"Requete vocale recue: {text[:80]}"
        try:
            ve.speak(reply)
        except Exception:
            pass
        return {"ok": True, "action": "speak", "result": {"spoken": reply}}

    def _agent_dream(self, text):
        if not GD_OK:
            return {"ok": False, "error": "gaia_dreams indisponible"}
        # genere un reve depuis les souvenirs, ou recit le dernier
        if any(w in text.lower() for w in ("dernier", "raconte", "quoi", "dis")):
            d = gd.dream_last()
            if not d:
                d = gd.dream_cycle()
        else:
            d = gd.dream_cycle()
        if not d:
            return {"ok": False, "error": "reve vide"}
        return {"ok": True, "action": "dream", "result": {
            "text": d.get("text"), "ts": d.get("ts"), "quality": d.get("quality")}}

    _DISPATCH = {
        "cyber": "_agent_cyber", "vision": "_agent_vision",
        "domotique": "_agent_domotique", "agenda": "_agent_agenda",
        "voice": "_agent_voice", "dream": "_agent_dream",
    }

    def route(self, text: str) -> dict:
        """Route une requete utilisateur vers le bon agent + apprend."""
        if not text or not text.strip():
            return {"ok": False, "error": "requete vide"}
        agent = _route_nemotron(text) or _route_heuristic(text)
        handler = getattr(self, self._DISPATCH.get(agent, "_agent_agenda"))
        try:
            res = handler(text)
            confidence = 0.9 if _route_nemotron(text) else 0.6
            out = {"ok": True, "agent": agent, "confidence": confidence,
                   "action": res.get("action"), "result": res.get("result"),
                   "error": res.get("error")}
        except Exception as e:
            out = {"ok": False, "agent": agent, "error": f"agent {agent}: {str(e)[:120]}"}
        if LL_OK:
            try:
                ll.record_feedback(f"[route:{agent}] {text[:120]}", kind="route", source="agent")
            except Exception:
                pass
        return out

    def learn_quality(self, chunk: str) -> float:
        """Evalue la qualite d'une reponse RAG via rag_judge."""
        if not RJ_OK:
            return 0.0
        try:
            return float(rj.judge(chunk))
        except Exception:
            return 0.0


_COORD = AgentCoordinator()


def route(text: str) -> dict:
    return _COORD.route(text)


def learn_quality(chunk: str) -> float:
    return _COORD.learn_quality(chunk)


if __name__ == "__main__":
    for t in ["scan le reseau", "ajoute une alarme 8h", "qui est devant la camera",
              "allume la lampe", "parle moi"]:
        gc.log_event("auto", t, "->", route(t, "info").get("agent"))
