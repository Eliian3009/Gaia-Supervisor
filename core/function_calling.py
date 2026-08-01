"""Function-calling par dispatch prompt (Gaia-Supervisor, 100% offline).

nemotron-nano n'a pas de function-calling natif fiable. On utilise donc un
protocole de prompt simple : Gaia peut emettre un ou plusieurs appels outils
dans sa reponse, encadres par des delimiteurs, que le backend parse et execute
via le ToolRegistry (kernel/tool.py). Aucun appel reseau externe, aucun modele
tier.

Format attendu dans la reponse du modele :
    ...texte libre...
    <<TOOL:{"name":"nom_outil","args":{"cle":"valeur"}}>>
    ...

Plusieurs blocs <<TOOL:...>> possibles (un par ligne typiquement).
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any, Optional

from kernel.tool import ToolRegistry  # pour typage seulement (importé paresseusement à l'exécution)

# Delimiteurs d'appel outil (non ambigus, peu presents dans le texte naturel)
TOOL_OPEN = "<<TOOL:"
TOOL_CLOSE = ">>"

# Prompt system injecte dans /api/chat pour activer le dispatch
FC_SYSTEM = (
    "Si l'utilisateur demande une action que tu peux faire via un outil Gaia "
    "(camera, fichier, agenda, recherche, reconnaissance faciale, etc.), "
    "emets l'appel entre delimiteurs exactement sous la forme :\n"
    "<<TOOL:{\"name\":\"nom_outil\",\"args\":{...}}>>\n"
    "Reste concis. Tu peux combiner texte naturel + un ou plusieurs appels "
    "<<TOOL:...>>. N'invente jamais un nom d'outil absent du registre."
)

# Regex construite depuis les constantes pour cohérence et maintenabilité.
# On capture le JSON entre accolades ; re.DOTALL permet les sauts de ligne dans les strings JSON.
# Le quantifieur *? (non-greedy) stoppe au premier >> rencontré.
_CALL_RE = re.compile(
    rf"{re.escape(TOOL_OPEN)}\s*(\{{.*?\}})\s*{re.escape(TOOL_CLOSE)}",
    re.DOTALL,
)

_log = logging.getLogger(__name__)


def parse_tool_calls(text: str) -> list[dict[str, Any]]:
    """Extrait les appels outils d'une reponse modele.

    Retourne une liste de dicts {name: str, args: dict} (args defaut = {}).
    Les blocs invalides (JSON malforme, champs manquants) sont ignores silencieusement.
    """
    calls: list[dict[str, Any]] = []
    if not text:
        return calls

    for m in _CALL_RE.finditer(text):
        raw = m.group(1)
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            _log.debug("Function-calling: JSON invalide ignore -> %s", raw[:120])
            continue

        if not isinstance(obj, dict):
            continue

        name = obj.get("name")
        if not isinstance(name, str) or not name:
            continue

        args = obj.get("args")
        if not isinstance(args, dict):
            args = {}

        calls.append({"name": name, "args": args})

    return calls


def execute_calls(
    calls: list[dict[str, Any]],
    registry: Optional[ToolRegistry] = None,
) -> list[dict[str, Any]]:
    """Execute les appels outils via le ToolRegistry.

    Retourne une liste de {name: str, result: Any}.
    - En cas de succes, `result` est la valeur de retour brute de l'outil.
    - En cas d'echec, `result` est un dict {"ok": False, "error": str}.
    """
    if registry is None:
        # Import paresseux pour eviter les cycles d'import au chargement du module.
        from kernel.tool import get_tool_registry

        registry = get_tool_registry()

    out: list[dict[str, Any]] = []
    for c in calls:
        name = c["name"]
        args = c.get("args", {})
        try:
            res = registry.call(name, **args)
        except Exception as e:  # noqa: BLE001 - on ne veut pas planter le chat
            _log.exception("Function-calling: erreur execution outil '%s'", name)
            res = {"ok": False, "error": str(e)}
        out.append({"name": name, "result": res})

    return out


def strip_tool_markers(text: str) -> str:
    """Retire les blocs <<TOOL:...>> de la reponse pour l'affichage naturel."""
    if not text:
        return ""
    return _CALL_RE.sub("", text).strip()


def run_function_calling(
    reply: str, registry: Optional[ToolRegistry] = None
) -> tuple[str, list[dict[str, Any]]]:
    """Pipeline complet : parse + execute + nettoie le texte.

    Retourne (texte_naturel, resultats_appels).
    """
    calls = parse_tool_calls(reply)
    results = execute_calls(calls, registry) if calls else []
    clean = strip_tool_markers(reply)
    return clean, results


def fc_system_prompt() -> str:
    return FC_SYSTEM