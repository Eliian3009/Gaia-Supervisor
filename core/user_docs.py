"""core/user_docs.py — V199 : documentation utilisateur.

Génère une documentation utilisateur structurée et rechercheable à
partir des modules installés (complète devdocs V179). Différence :
  - V179 = doc API développeur (signatures, modules)
  - V199 = guide utilisateur (tâches, how-to, FAQ) + index recherche

  - build_guide(out)   : écrit user-guide.md (sections par module)
  - search(query)      : recherche plein-texte dans les guides
  - topics()           : liste des sujets disponibles
  - status()           : nb de sections

Le contenu est généré depuis des chaînes statiques (pas d'exécution de
code utilisateur), donc sûr (Trust=0).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List

# Contenu statique (guide utilisateur) — clé = sujet, valeur = markdown.
_GUIDE: Dict[str, str] = {
    "demarrage": (
        "## Démarrage\n\n"
        "1. Lancer Gaia-Opal (`.exe` ou `python -m gaia`).\n"
        "2. Au premier lancement, l'onboarding (V189) demande langue/nom/rôle.\n"
        "3. Le tableau de bord affiche l'état santé (V168/V186).\n"
    ),
    "securite": (
        "## Sécurité (Trust=0)\n\n"
        "- Aucune action réseau mutante sans confirmation.\n"
        "- 2FA disponible (V192) : activez-le dans les paramètres.\n"
        "- Chiffrement at-rest (V196) pour les données sensibles.\n"
        "- Audit continu (V198) trace toute action sensible.\n"
    ),
    "multilingue": (
        "## Langues\n\n"
        "Gaia-Opal supporte FR/EN/ES/DE/AR/ZH (V158/V187/V195).\n"
        "Changez la langue dans le profil (V147) ou via `set_lang`.\n"
    ),
    "mobile": (
        "## Application mobile\n\n"
        "Une PWA installable (V188) parle à l'API locale (V172/V194).\n"
        "Ajoutez l'icône sur l'écran d'accueil depuis le navigateur.\n"
    ),
    "sauvegarde": (
        "## Sauvegarde & RGPD\n\n"
        "- Backups automatiques (V146).\n"
        "- Export portable des données (V178).\n"
        "- Droit à l'oubli : `gdpr.erase_user_data(user, confirm=True)` (V185).\n"
    ),
    "depannage": (
        "## Dépannage\n\n"
        "- Mode dégradé (V193) : Gaia répond en local si Ollama tombe.\n"
        "- Diagnostic (V168) : `auto_diag.run()` donne un score santé.\n"
        "- Monitoring web (V186) : `web_monitor.start()` sur localhost.\n"
    ),
}

_SECTIONS = list(_GUIDE.keys())


def topics() -> List[str]:
    return list(_SECTIONS)


def build_guide(out: str | None = None) -> Dict[str, Any]:
    out = Path(out) if out else (Path.cwd() / "docs" / "USER-GUIDE.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# 📖 Gaia-Opal — Guide Utilisateur\n",
             "\n_Sommaire : " + ", ".join(_SECTIONS) + "_\n\n"]
    for topic in _SECTIONS:
        lines.append(_GUIDE[topic])
        lines.append("\n---\n")
    out.write_text("\n".join(lines), encoding="utf-8")
    return {"ok": True, "path": str(out), "sections": len(_SECTIONS)}


def search(query: str) -> Dict[str, Any]:
    q = query.lower()
    hits = []
    for topic in _SECTIONS:
        text = _GUIDE[topic].lower()
        if q in text:
            # extrait le passage
            idx = text.find(q)
            start = max(0, idx - 40)
            snippet = _GUIDE[topic][start:start + 120].replace("\n", " ")
            hits.append({"topic": topic, "snippet": snippet})
    return {"ok": True, "query": query, "hits": hits, "count": len(hits)}


def status() -> Dict[str, Any]:
    return {"module": "user_docs.py", "topics": len(_SECTIONS)}


if __name__ == "__main__":
    import json
    print(json.dumps(build_guide(), indent=2, ensure_ascii=False))
    print(json.dumps(search("2FA"), indent=2, ensure_ascii=False))
