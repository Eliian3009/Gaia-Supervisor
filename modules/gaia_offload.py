"""gaia_offload.py - Offload intelligent des taches LLM (NORME gaia_common).
Cette machine = PUISSANCE (Ollama 192.168.2.38:11434, nemotron-nano:9b coherence).
Mini-PC = TETE (Ryzen9 8845HS, 192.168.2.50:11434, modeles 3B taches simples).
Route une tache vers le bon backend selon sa complexite + disponibilite.
Offline-first, Trust=0. Degrade en silence si un backend tombe.
"""
import gaia_common as gc
import requests

# Backends connus (configurables via gaia_common.cfg si besoin)
PUISSANCE = gc.cfg("ollama_base", "http://192.168.2.38:11434")
TETE = gc.cfg("ollama_tete", "http://192.168.2.50:11434")

# Taches simples -> mini-PC (modele 3B), taches lourdes -> puissance
SIMPLE = {"chat", "rappel", "triage", "classification", "nom", "extraction"}
LOURD = {"resume", "analyse", "code", "coherence", "redaction", "raisonnement"}


def ping(base: str, timeout: float = 1.5) -> bool:
    """True si le backend Ollama repond."""
    try:
        r = requests.get(base.rstrip("/") + "/api/tags", timeout=timeout)
        return r.status_code == 200
    except Exception:
        return False


def select_backend(task: str = "chat", complexity: str = "auto") -> str:
    """Retourne l'ollama_base a utiliser pour la tache.
    complexity: 'simple'|'lourd'|'auto'.
    Priorise le backend le plus proche de la complexite, fallback si down.
    """
    t = (task or "").lower()
    if complexity == "lourd" or any(k in t for k in LOURD):
        # gros modele sur puissance
        if ping(PUISSANCE):
            return PUISSANCE
        return TETE if ping(TETE) else PUISSANCE
    if complexity == "simple" or any(k in t for k in SIMPLE):
        # tache simple sur mini-PC si dispo, sinon puissance
        if ping(TETE):
            return TETE
        return PUISSANCE if ping(PUISSANCE) else TETE
    # auto: tente mini-PC d'abord (eco), fallback puissance
    return TETE if ping(TETE) else (PUISSANCE if ping(PUISSANCE) else TETE)


def status() -> dict:
    """Etat des backends (NORME)."""
    return gc.ok(
        puissance=PUISSANCE,
        tete=TETE,
        puissance_up=ping(PUISSANCE),
        tete_up=ping(TETE),
        current=select_backend(),
    )
