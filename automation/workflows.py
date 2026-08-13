"""
workflows.py - Boucles de travail (routines automatisées) Gaia-Opal.

Une "boucle de travail" enchaîne des outils du ToolRegistry selon un déclencheur.
Offline-first : tout s'exécute localement, pas de dépendance réseau.

Norme: aucune IP/chemin en dur; tout via gaia_common.cfg.
Exemples de routines:
  - routine_matin: allumer lumière + café + musique + briefing agenda
  - routine_soir: couper lumière + sauvegarde + mode basse conso
  - surveillance: healthcheck noeuds + alerte ntfy si anomaly
"""

from __future__ import annotations

import logging
from typing import Callable, Optional

logger = logging.getLogger(__name__)

# Registre des boucles de travail (id -> callable(ctx))
WORKFLOWS: dict[str, Callable] = {}


def register_wf(id: str):
    """Décorateur: enregistre une boucle de travail."""
    def deco(fn: Callable):
        WORKFLOWS[id] = fn
        return fn
    return deco


def list_workflows() -> list[dict]:
    """Liste des boucles disponibles (pour l'UI / Ga-ia)."""
    meta = {
        "routine_matin": "Allume lumière + café + musique + briefing agenda",
        "routine_soir": "Coupe lumière + sauvegarde vault + basse conso",
        "surveillance": "Healthcheck noeuds + alerte ntfy si anomalie",
        "autonomie_step": "Une itération O-R-A-V (observer/raisonner/agir/vérifier)",
    }
    return [{"id": wid, "description": meta.get(wid, "")} for wid in WORKFLOWS]


def run_workflow(id: str, ctx: Optional[dict] = None) -> dict:
    """Exécute une boucle de travail par id. Retourne le contexte résultat."""
    fn = WORKFLOWS.get(id)
    if not fn:
        return {"error": f"workflow inconnu: {id}"}
    try:
        return fn(dict(ctx or {}))
    except Exception as e:
        logger.error("Workflow %s error: %s", id, e)
        return {"error": str(e)}


# ── Boucles concrètes ──────────────────────────────────────────────────────

@register_wf("routine_matin")
def routine_matin(ctx: dict) -> dict:
    """Déclencheur: réveil / présence détectée le matin."""
    from kernel.tool import get_tool_registry
    reg = get_tool_registry()
    steps = []
    # 1) lumière (si domotique dispo)
    try:
        reg.call("toggle", target="lumiere", state="on")
        steps.append("lumiere:on")
    except Exception:
        steps.append("lumiere:n/a")
    # 2) café (prise connectée)
    try:
        reg.call("toggle", target="cafe", state="on")
        steps.append("cafe:on")
    except Exception:
        steps.append("cafe:n/a")
    # 3) musique
    try:
        reg.call("speak", text="Bonjour, démarrage de la matinée")
        steps.append("greeting:ok")
    except Exception:
        steps.append("greeting:n/a")
    # 4) briefing agenda du jour
    try:
        due = reg.call("agenda_due_now")
        steps.append(f"agenda:{len(due.get('items', [])) if isinstance(due, dict) else 0} tâches")
    except Exception:
        steps.append("agenda:n/a")
    ctx["routine_matin"] = steps
    return ctx


@register_wf("routine_soir")
def routine_soir(ctx: dict) -> dict:
    """Déclencheur: soirée / absent."""
    from kernel.tool import get_tool_registry
    reg = get_tool_registry()
    steps = []
    try:
        reg.call("toggle", target="lumiere", state="off")
        steps.append("lumiere:off")
    except Exception:
        steps.append("lumiere:n/a")
    try:
        reg.call("backup")
        steps.append("backup:ok")
    except Exception:
        steps.append("backup:n/a")
    try:
        reg.call("toggle", target="energie", state="low")
        steps.append("energie:low")
    except Exception:
        steps.append("energie:n/a")
    ctx["routine_soir"] = steps
    return ctx


@register_wf("surveillance")
def surveillance(ctx: dict) -> dict:
    """Healthcheck continu des noeuds + alerte."""
    from kernel.tool import get_tool_registry
    reg = get_tool_registry()
    try:
        health = reg.call("nodes_healthcheck")
        ctx["nodes_health"] = health
        # alerte si un noeud down
        down = [n for n, s in (health.items() if isinstance(health, dict) else []) if s.get("reachable") is False]
        if down:
            ctx["alert"] = f"noeuds injoignables: {down}"
    except Exception as e:
        ctx["surveillance_error"] = str(e)
    return ctx


@register_wf("autonomie_step")
def autonomie_step(ctx: dict) -> dict:
    """Une itération de la boucle autonome (O-R-A-V)."""
    from kernel.tool import get_tool_registry
    reg = get_tool_registry()
    try:
        obs = reg.call("Observation")
        plan = reg.call("Plan", observation=obs)
        act = reg.call("Action", plan=plan)
        verify = reg.call("GaiaAgentLoop")
        ctx["autonomy"] = {"obs": bool(obs), "plan": bool(plan), "act": bool(act), "verify": bool(verify)}
    except Exception as e:
        ctx["autonomy_error"] = str(e)
    return ctx


if __name__ == "__main__":
    print(f"{len(WORKFLOWS)} boucles de travail:")
    for w in list_workflows():
        print(f"  - {w['id']}: {w['description']}")
