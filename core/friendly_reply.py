"""Formate les réponses Gaia en langage courant (sans code ni JSON brut)."""
from __future__ import annotations

import json
import re


def describe_user_request(text: str) -> str:
    """Réflexion affichée avant exécution — langage naturel."""
    t = (text or "").strip()
    if not t:
        return "Je réfléchis à votre demande…"
    low = t.lower()
    try:
        from core.nl_intents import match_intent

        m = match_intent(t, min_score=15.0)
        if m and m.spec.label:
            return f"Je comprends : {m.spec.label.lower()} — je m'en occupe."
    except Exception:
        pass

    hints = [
        (("image", "dessin", "illustr", "photo"), "Vous voulez créer une image — je lance la génération."),
        (("3d", "stl", "modèle"), "Vous souhaitez un objet 3D — je prépare la création."),
        (("code", "script", "programme"), "Vous demandez du code — je vais vous aider à le produire."),
        (("caméra", "camera", "voir", "regarder"), "Vous voulez utiliser la caméra — je l'active."),
        (("micro", "parler", "écouter", "voix"), "Vous voulez utiliser le micro — je le prépare."),
        (("wifi", "réseau", "reseau"), "Vous demandez une action réseau — je vérifie les options."),
        (("mail", "courriel", "email"), "C'est lié au courriel — je vous guide."),
        (("agenda", "rappel", "planning"), "Je regarde votre agenda."),
        (("autopilot", "autonome", "tout seul"), "Vous parlez du mode autonome — je vérifie Autopilot."),
        (("déploie", "deploy", "publie"), "Vous voulez déployer — cela nécessite une confirmation."),
    ]
    for keys, msg in hints:
        if any(k in low for k in keys):
            return msg
    if low.startswith(("autopilot on", "active l'autopilot", "mode autonome")):
        return "Vous activez le mode autonome — Autopilot va prendre le relais."
    if low.startswith(("autopilot off", "arrête l'autopilot")):
        return "Vous désactivez le mode autonome — retour au mode guidé."
    return f"Je réfléchis à : « {t[:80]}{'…' if len(t) > 80 else ''} »"


def to_friendly(text: str, *, max_len: int = 1200) -> str:
    """Nettoie une réponse agent pour l'affichage novice."""
    if not text:
        return "C'est fait."
    out = text.strip()

    # Remplace blocs JSON par résumé lisible
    if out.startswith("{") or out.startswith("["):
        try:
            data = json.loads(out)
            if isinstance(data, dict):
                if data.get("ok"):
                    return _summarize_ok(data)
                err = data.get("error") or data.get("message")
                if err:
                    return f"Je n'ai pas pu terminer : {err}"
        except Exception:
            pass

    # Supprime chemins fichiers longs et blocs code
    out = re.sub(r"`[^`]+`", "", out)
    out = re.sub(r"\{[^{}]{20,}\}", "", out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    out = re.sub(r"^\s*›\s*.*$", "", out, flags=re.MULTILINE)
    out = re.sub(r"\.py\b|core/|modules/|apps/", "", out)
    out = re.sub(r"\s{2,}", " ", out).strip()

    if not out:
        return "C'est fait — dites-moi si vous voulez autre chose."
    if len(out) > max_len:
        out = out[: max_len - 1].rsplit(" ", 1)[0] + "…"
    return out


def _summarize_ok(data: dict) -> str:
    if "message" in data and isinstance(data["message"], str):
        return to_friendly(data["message"])
    if "result" in data:
        r = data["result"]
        if isinstance(r, str) and r and not r.startswith("{"):
            return to_friendly(r)
        if isinstance(r, list):
            return f"J'ai trouvé {len(r)} élément(s)."
    if "path" in data:
        return "Fichier créé — vous pouvez le retrouver dans vos dossiers Gaia."
    if data.get("ok"):
        return "C'est fait."
    return "Terminé."
