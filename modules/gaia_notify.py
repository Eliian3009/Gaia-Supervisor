"""
gaia_notify.py - Notifications push Gaia (hors-reseau, vers iPhone).
Utilise ntfy.sh (libre, sans compte) ou un serveur ntfy auto-heberge.
Sert aux alertes : entree/sortie, identification visage, intrusion reseau.

Utilisation :
  from gaia_notify import notify
  notify("Identification", "Eliian detecte par la camera", priority="high")
  notify("Intrusion", "Nouveau peripherique sur le WiFi", priority="max")

Norme : utilise gaia_common pour la config (topic ntfy dans gaia.json).
Sans internet, ntfy ne marche pas -> on degrade en silence (Trust=0 local-first).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc

# topic ntfy configure dans gaia.json : {"ntfy_topic": "gaia-xxxx", "ntfy_base": "https://ntfy.sh"}
DEFAULT_TOPIC = "gaia-local-mesh"
DEFAULT_BASE = "https://ntfy.sh"


def _topic():
    c = gc.load_cfg()
    return c.get("ntfy_topic", DEFAULT_TOPIC), c.get("ntfy_base", DEFAULT_BASE)


def notify(title, message, priority="default", tags=None):
    """Envoie une notif push vers l'iPhone via ntfy. Degrade silencieusement."""
    try:
        import requests
        topic, base = _topic()
        headers = {"Title": title, "Priority": str(priority)}
        if tags:
            headers["Tags"] = tags
        requests.post(f"{base}/{topic}", data=message.encode("utf-8"),
                      headers=headers, timeout=10)
        return True
    except Exception:
        # hors-reseau ou ntfy HS : on ne plante pas Gaia
        return False


def entry_event(name="Inconnu"):
    """Notification entree (identification visage)."""
    return notify("Entree", f"{name} est arrive", priority="high", tags="house")


def exit_event(name="Inconnu"):
    """Notification sortie."""
    return notify("Sortie", f"{name} est parti", priority="default", tags="wave")


def intrusion_event(detail=""):
    """Notification intrusion reseau."""
    return notify("Intrusion", f"Peripherique inconnu: {detail}", priority="max", tags="rotating_light")


def mail_unread_event(count: int, mailbox: str = ""):
    """Notification nouveaux courriels non lus (Microsoft Graph)."""
    who = mailbox or "Microsoft"
    return notify("Courriel", f"{count} non lu(s) — {who}", priority="default", tags="email")


if __name__ == "__main__":
    ok = notify("Test Gaia", "Lien iPhone actif (ntfy)", priority="default", tags="bell")
    gc.log_event("auto", "notify test:", "envoye" if ok else "echec (hors-reseau ?)", "info")
