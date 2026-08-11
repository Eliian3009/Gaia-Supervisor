"""Types partagés — équipe d'agents Gaia-Opal."""
from __future__ import annotations

from dataclasses import dataclass

# Apps shell / navigation — pas d'agent dédié (routage auto)
SHELL_APP_IDS = frozenset({"cube"})


@dataclass(frozen=True)
class SpecialistAgent:
    id: str
    label: str
    icon: str
    description: str
    keywords: tuple[str, ...] = ()
    app_ids: tuple[str, ...] = ()
    system_hint: str = ""
    ui_visible: bool = True  # False = interne Ga-ia uniquement (ex. Savoir)
