"""core/i18n.py — V158 : multilingue FR/EN.

Catalogue de traductions + fonction `t()` branchée sur la préférence
`lang` du profil actif (V147). Zéro dépendance, dictionnaire plat.

  - t(key, **kwargs)   : traduit une clé dans la langue active
  - set_lang(lang)     : force une langue (test/démo)
  - lang()             : langue active (profil -> env -> 'fr')
  - available()        : langues dispo + nb de clés

Convention : les clés sont des identifiants courts ("ui.refresh",
"action.allume_lumiere"). Les valeurs contiennent {placeholders} pour
l'interpolation. Langue inconnue -> 'fr' (défaut, jamais de KeyError :
clé manquante -> la clé elle-même, visible pour compléter le catalogue).
"""
from __future__ import annotations

import os
from typing import Any, Dict

# Catalogue minimal FR/EN — clés des panneaux et actions principales.
_CATALOG: Dict[str, Dict[str, str]] = {
    "fr": {
        "ui.refresh": "Actualiser",
        "ui.search": "Rechercher",
        "ui.close": "Fermer",
        "ui.save": "Enregistrer",
        "ui.cancel": "Annuler",
        "ui.delete": "Supprimer",
        "ui.load": "Charger",
        "ui.unload": "Décharger",
        "ui.on": "Activé",
        "ui.off": "Désactivé",
        "ui.status": "Statut",
        "ui.actions": "Actions",
        "ui.permissions": "Permissions",
        "ui.plugins": "Plugins",
        "ui.settings": "Paramètres",
        "ui.help": "Aide",
        "ui.error": "Erreur",
        "ui.ok": "OK",
        "ui.pending": "En attente",
        "ui.done": "Terminé",
        "ui.running": "En cours",
        "ui.paused": "En pause",
        "ui.unknown": "Inconnu",
        "state.nominal": "Nominal",
        "state.degraded": "Dégradé",
        "state.critical": "Critique",
        "state.online": "En ligne",
        "state.offline": "Hors ligne",
        "state.up": "Actif",
        "state.down": "Inactif",
        "action.allume_lumiere": "Allume la lumière",
        "action.eteint_lumiere": "Éteint la lumière",
        "action.envoie_mail": "Envoie un mail",
        "action.ajoute_rdv": "Ajoute un rendez-vous",
        "action.generer_3d": "Génère un objet 3D",
        "action.scan_reseau": "Scanne le réseau",
        "action.lance_backup": "Lance une sauvegarde",
        "action.diagnostic": "Lance le diagnostic",
        "msg.backup_ok": "Sauvegarde terminée ({n} fichiers)",
        "msg.backup_stale": "Dernier backup il y a {jours} j",
        "msg.plugin_loaded": "Plugin chargé : {name}",
        "msg.plugin_unloaded": "Plugin déchargé : {name}",
        "msg.peer_down": "Nœud distant hors ligne",
        "msg.peer_up": "Nœud distant en ligne",
        "msg.rule_created": "Règle créée : {nom}",
        "msg.mem_recorded": "Événement mémorisé",
    },
    "en": {
        "ui.refresh": "Refresh",
        "ui.search": "Search",
        "ui.close": "Close",
        "ui.save": "Save",
        "ui.cancel": "Cancel",
        "ui.delete": "Delete",
        "ui.load": "Load",
        "ui.unload": "Unload",
        "ui.on": "On",
        "ui.off": "Off",
        "ui.status": "Status",
        "ui.actions": "Actions",
        "ui.permissions": "Permissions",
        "ui.plugins": "Plugins",
        "ui.settings": "Settings",
        "ui.help": "Help",
        "ui.error": "Error",
        "ui.ok": "OK",
        "ui.pending": "Pending",
        "ui.done": "Done",
        "ui.running": "Running",
        "ui.paused": "Paused",
        "ui.unknown": "Unknown",
        "state.nominal": "Nominal",
        "state.degraded": "Degraded",
        "state.critical": "Critical",
        "state.online": "Online",
        "state.offline": "Offline",
        "state.up": "Up",
        "state.down": "Down",
        "action.allume_lumiere": "Turn on the light",
        "action.eteint_lumiere": "Turn off the light",
        "action.envoie_mail": "Send an email",
        "action.ajoute_rdv": "Add an appointment",
        "action.generer_3d": "Generate a 3D object",
        "action.scan_reseau": "Scan the network",
        "action.lance_backup": "Run a backup",
        "action.diagnostic": "Run diagnostics",
        "msg.backup_ok": "Backup done ({n} files)",
        "msg.backup_stale": "Last backup {jours} days ago",
        "msg.plugin_loaded": "Plugin loaded: {name}",
        "msg.plugin_unloaded": "Plugin unloaded: {name}",
        "msg.peer_down": "Remote node offline",
        "msg.peer_up": "Remote node online",
        "msg.rule_created": "Rule created: {nom}",
        "msg.mem_recorded": "Event remembered",
    },
}

_forced_lang: str | None = None


def available() -> Dict[str, Any]:
    return {"langues": sorted(_CATALOG.keys()),
            "cles": {lng: len(cat) for lng, cat in _CATALOG.items()}}


def _profile_lang() -> str:
    try:
        from core import user_profiles as up
        return str(up.get_pref("lang", "fr"))
    except Exception:
        return ""


def lang() -> str:
    if _forced_lang:
        return _forced_lang
    pl = _profile_lang()
    if pl in _CATALOG:
        return pl
    env = os.environ.get("GAIA_LANG", "")
    if env in _CATALOG:
        return env
    return "fr"


def set_lang(lng: str) -> Dict[str, Any]:
    global _forced_lang
    if lng in _CATALOG:
        _forced_lang = lng
        return {"ok": True, "lang": lng}
    return {"ok": False, "error": f"langue inconnue: {lng} (dispo: {sorted(_CATALOG)})"}


def reset_lang() -> None:
    global _forced_lang
    _forced_lang = None


def t(key: str, **kwargs: Any) -> str:
    """Traduit une clé dans la langue active. Jamais de KeyError."""
    lng = lang()
    cat = _CATALOG.get(lng, _CATALOG["fr"])
    tmpl = cat.get(key)
    if tmpl is None:
        return key  # clé manquante : visible pour compléter le catalogue
    try:
        return tmpl.format(**kwargs) if kwargs else tmpl
    except (KeyError, IndexError, ValueError):
        return tmpl


def status() -> Dict[str, Any]:
    return {"module": "i18n.py", "lang": lang(), **available()}


if __name__ == "__main__":
    import json
    print(json.dumps(status(), indent=2, ensure_ascii=False))
