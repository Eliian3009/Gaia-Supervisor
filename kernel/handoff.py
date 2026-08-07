"""
kernel/handoff.py — Pattern Handoff (Volume 12) : transfert de contexte sans perte.

L'agent B qui reprend une tâche lit un résumé structuré (le Handoff), pas
l'historique brut : objectif, état courant, décisions prises, fichiers touchés.
Le Handoff circule sur le bus comme un message standard {id, type, payload, ts}.

Utilisation:
    h = create_handoff("agent-a", "agent-b", "Déployer le module X",
                       état="analyse terminée", fichiers_touchés=["kernel/x.py"])
    send_handoff(bus, h)            # publie 'handoff.transfer' sur le bus
    h2 = parse_handoff(h.to_json()) # reprise par l'agent B
    if check_loop(history):         # boucle de handoff détectée (>= max)
        ...
"""

import json
import time
from dataclasses import dataclass, field
from typing import Any, Optional

from .eventbus import EventBus, make_message

# Nom d'événement du bus pour un transfert de contexte entre agents.
EVENT_HANDOFF_TRANSFER = "handoff.transfer"

# Seuil par défaut de détection de boucle (Volume 12 : max 5).
DEFAULT_MAX_HANDOFFS = 5


@dataclass
class Handoff:
    """Résumé structuré du contexte transféré entre deux agents.

    Champs (tous sérialisables JSON) :
      - agent_source    : agent qui cède la main
      - agent_target    : agent qui reprend la tâche
      - objectif        : but de la tâche (l'info critique, jamais perdue)
      - état            : état courant du travail (ce qui est fait / reste à faire)
      - décisions       : décisions prises jusqu'ici (list[str])
      - fichiers_touchés: fichiers modifiés/consultés (list[str])
      - ts              : timestamp de création (epoch float)
    """

    agent_source: str
    agent_target: str
    objectif: str
    état: str = ""
    décisions: list = field(default_factory=list)
    fichiers_touchés: list = field(default_factory=list)
    ts: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        """Sérialise en dict JSON-safe (copies des listes)."""
        return {
            "agent_source": self.agent_source,
            "agent_target": self.agent_target,
            "objectif": self.objectif,
            "état": self.état,
            "décisions": list(self.décisions),
            "fichiers_touchés": list(self.fichiers_touchés),
            "ts": self.ts,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Handoff":
        """Reconstruit un Handoff depuis un dict (champs manquants → défauts)."""
        return cls(
            agent_source=data["agent_source"],
            agent_target=data["agent_target"],
            objectif=data["objectif"],
            état=data.get("état", ""),
            décisions=list(data.get("décisions") or []),
            fichiers_touchés=list(data.get("fichiers_touchés") or []),
            ts=float(data.get("ts") or time.time()),
        )

    def to_json(self) -> str:
        """Sérialise en chaîne JSON (utf-8, accents conservés)."""
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def from_json(cls, raw: str) -> "Handoff":
        """Reconstruit un Handoff depuis une chaîne JSON."""
        return cls.from_dict(json.loads(raw))


def create_handoff(source: str, target: str, objectif: str,
                   état: str = "", décisions: Optional[list] = None,
                   fichiers_touchés: Optional[list] = None) -> Handoff:
    """Construit un Handoff en validant les champs critiques.

    Lève ValueError si source/target/objectif sont absents ou vides :
    un handoff sans objectif ne peut pas être repris sans perte de contexte.
    """
    if not isinstance(source, str) or not source.strip():
        raise ValueError("agent_source doit être une chaîne non vide")
    if not isinstance(target, str) or not target.strip():
        raise ValueError("agent_target doit être une chaîne non vide")
    if not isinstance(objectif, str) or not objectif.strip():
        raise ValueError("objectif doit être une chaîne non vide")
    return Handoff(
        agent_source=source,
        agent_target=target,
        objectif=objectif,
        état=état or "",
        décisions=list(décisions or []),
        fichiers_touchés=list(fichiers_touchés or []),
    )


def parse_handoff(data: Any) -> Optional[Handoff]:
    """Valide/normalise un handoff (dict ou chaîne JSON).

    Retourne un Handoff ou None si invalide (champs critiques manquants
    ou non-chaînes). Ne lève jamais — même contrat que parse_message.
    """
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except Exception:
            return None
    if not isinstance(data, dict):
        return None
    for key in ("agent_source", "agent_target", "objectif"):
        val = data.get(key)
        if not isinstance(val, str) or not val.strip():
            return None
    try:
        return Handoff.from_dict(data)
    except Exception:
        return None


def send_handoff(bus: EventBus, handoff: Handoff) -> dict:
    """Publie un handoff sur le bus en tant que message 'handoff.transfer'.

    Le payload est le dict du handoff (sérialisable JSON), donc le message
    traverse le bus local comme le transport réseau sans perte.
    Retourne le message construit par make_message.
    """
    if not isinstance(handoff, Handoff):
        raise TypeError(f"handoff doit être un Handoff, pas {type(handoff)}")
    message = make_message(EVENT_HANDOFF_TRANSFER, handoff.to_dict())
    bus.emit(EVENT_HANDOFF_TRANSFER, message)
    return message


def check_loop(history: list, max_handoffs: int = DEFAULT_MAX_HANDOFFS) -> bool:
    """Détecte une boucle de handoff dans l'historique des transferts.

    `history` : liste de Handoff (ou dicts, ex: payloads d'événements bus).
    Compte les paires (agent_source → agent_target) : si la même paire
    apparaît >= max_handoffs fois, c'est une boucle → True.
    """
    pairs = {}
    for item in history:
        if isinstance(item, Handoff):
            pair = (item.agent_source, item.agent_target)
        elif isinstance(item, dict):
            h = parse_handoff(item)
            if h is None:
                continue
            pair = (h.agent_source, h.agent_target)
        else:
            continue
        pairs[pair] = pairs.get(pair, 0) + 1
        if pairs[pair] >= max_handoffs:
            return True
    return False
