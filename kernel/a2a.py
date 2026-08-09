"""
kernel/a2a.py — Protocol A2A (Volume 14) : interopérabilité Agent-to-Agent 2026.

Standard A2A minimal (voir docs/roadmap/volet-02-orchestration.md) :
  - AgentCard   : carte d'agent annoncée à l'annuaire (identité + capabilities)
  - A2ARegistry : annuaire local des agents — enregistrement, retrait, découverte
  - Task        : unité de travail échangée entre agents (sender -> target)
  - submit_task : valide l'expéditeur/cible contre l'annuaire, puis enregistre
  - publish_task: embarque la tâche dans un message bus standard {id, type, payload, ts}

La tâche A2A circule dans le `payload` du message standard de l'eventbus
(make_message), donc elle traverse le bus local comme le transport réseau sans
adaptation — même contrat que Handoff (Volume 12) et GroupChat (Volume 13).

Extension future (agents externes, autres machines / HF Spaces) : la carte porte
un `endpoint` optionnel ; l'annuaire reste la seule source de découverte.

Utilisation:
    reg = A2ARegistry()
    reg.register(AgentCard("alpha", "Agent Alpha", ["llm", "vision"]))
    reg.register(AgentCard("beta",  "Agent Beta",  ["llm"]))
    reg.discover(capability="llm")             # -> [carte alpha, carte beta]
    t = create_task("alpha", "beta", "llm", {"prompt": "..."})
    submit_task(reg, t)                        # validé + enregistré
    publish_task(bus, t)                       # publie 'a2a.task' sur le bus
"""

import json
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Optional

from .eventbus import EventBus, make_message

# Nom d'événement du bus pour une tâche A2A.
EVENT_TASK = "a2a.task"

# Statuts de tâche A2A (ensemble minimal — non exhaustif).
TASK_STATUSES = {"pending", "accepted", "rejected", "running", "done", "failed"}
DEFAULT_TASK_STATUS = "pending"


# ── Carte d'agent ─────────────────────────────────────────────

@dataclass
class AgentCard:
    """Carte d'agent A2A : identité + capacités annoncées à l'annuaire.

    Champs (tous sérialisables JSON) :
      - agent_id     : identifiant unique de l'agent (clé de l'annuaire)
      - name         : nom lisible de l'agent
      - capabilities : capacités déclarées (list[str]) — base de la découverte
      - endpoint     : adresse optionnelle de l'agent (None = agent local)
      - ts           : timestamp d'annonce (epoch float)
    """

    agent_id: str
    name: str = ""
    capabilities: list = field(default_factory=list)
    endpoint: Optional[str] = None
    ts: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        """Sérialise en dict JSON-safe (copies des listes)."""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "capabilities": list(self.capabilities),
            "endpoint": self.endpoint,
            "ts": self.ts,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AgentCard":
        """Reconstruit une carte depuis un dict (champs manquants → défauts)."""
        return cls(
            agent_id=data["agent_id"],
            name=data.get("name", ""),
            capabilities=list(data.get("capabilities") or []),
            endpoint=data.get("endpoint"),
            ts=float(data.get("ts") or time.time()),
        )

    def to_json(self) -> str:
        """Sérialise en chaîne JSON (utf-8, accents conservés)."""
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def from_json(cls, raw: str) -> "AgentCard":
        """Reconstruit une carte depuis une chaîne JSON."""
        return cls.from_dict(json.loads(raw))


# ── Annuaire A2A ──────────────────────────────────────────────

class A2ARegistry:
    """Annuaire local des agents A2A (Volume 14 : découverte).

    - register(card)   : annonce/met à jour une carte (thread-safe)
    - unregister(id)   : retire un agent de l'annuaire
    - discover(cap)    : liste les cartes, filtrées par capacité si demandé
    - all()            : copie complète de l'annuaire
    - has(id)          : présence d'un agent (validation des tâches)
    - tasks()          : trace des tâches soumises (copie)
    """

    def __init__(self):
        self._cards: dict[str, AgentCard] = {}
        self._tasks: dict[str, dict] = {}
        self._lock = threading.RLock()

    # ── Cartes ────────────────────────────────────────────────

    def register(self, card: AgentCard) -> dict:
        """Annonce (ou met à jour) une carte d'agent dans l'annuaire."""
        if not isinstance(card, AgentCard):
            return {"ok": False, "error": f"carte doit être un AgentCard, pas {type(card)}"}
        agent_id = card.agent_id
        if not isinstance(agent_id, str) or not agent_id.strip():
            return {"ok": False, "error": "agent_id doit être une chaîne non vide"}
        if not all(isinstance(c, str) for c in card.capabilities):
            return {"ok": False, "error": "capabilities doit être une liste de chaînes"}
        with self._lock:
            existed = agent_id in self._cards
            self._cards[agent_id] = card
        return {"ok": True, "agent": agent_id, "updated": existed}

    def unregister(self, agent_id: str) -> dict:
        """Retire un agent de l'annuaire."""
        with self._lock:
            if agent_id not in self._cards:
                return {"ok": False, "error": f"agent '{agent_id}' absent de l'annuaire A2A"}
            card = self._cards.pop(agent_id)
            return {"ok": True, "agent": agent_id, "card": card.to_dict()}

    def discover(self, capability: Optional[str] = None) -> list:
        """Liste les cartes d'agents (copie, triée par agent_id).

        Si `capability` est fournie, ne garde que les agents qui la déclarent.
        """
        with self._lock:
            cards = sorted(self._cards.values(), key=lambda c: c.agent_id)
        if capability is None:
            return list(cards)
        return [c for c in cards if capability in c.capabilities]

    def all(self) -> list:
        """Copie complète de l'annuaire (équivalent de discover() sans filtre)."""
        return self.discover()

    def has(self, agent_id: str) -> bool:
        """L'agent est-il enregistré dans l'annuaire ?"""
        with self._lock:
            return agent_id in self._cards

    # ── Tâches ────────────────────────────────────────────────

    def tasks(self) -> list:
        """Trace des tâches soumises (copie, ordre d'arrivée)."""
        with self._lock:
            return list(self._tasks.values())

    def get_task(self, task_id: str) -> Optional[dict]:
        """Retourne une tâche soumise (copie) ou None."""
        with self._lock:
            task = self._tasks.get(task_id)
            return dict(task) if task is not None else None


# ── Tâche A2A ─────────────────────────────────────────────────

@dataclass
class Task:
    """Unité de travail A2A échangée entre deux agents connus de l'annuaire.

    Champs (tous sérialisables JSON) :
      - task_id : identifiant de la tâche (auto-généré si absent)
      - sender  : agent expéditeur (doit être enregistré dans l'annuaire)
      - target  : agent destinataire (doit être enregistré dans l'annuaire)
      - kind    : nature de la tâche (ex: 'llm', 'vision', 'code') — routage
      - payload : données de la tâche (dict JSON-sérialisable)
      - status  : statut A2A (défaut 'pending')
    """

    task_id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    sender: str = ""
    target: str = ""
    kind: str = "task"
    payload: Any = None
    status: str = DEFAULT_TASK_STATUS

    def to_dict(self) -> dict:
        """Sérialise en dict JSON-safe."""
        return {
            "task_id": self.task_id,
            "sender": self.sender,
            "target": self.target,
            "kind": self.kind,
            "payload": self.payload,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Reconstruit une tâche depuis un dict (champs manquants → défauts)."""
        return cls(
            task_id=data.get("task_id") or uuid.uuid4().hex[:16],
            sender=data.get("sender", ""),
            target=data.get("target", ""),
            kind=data.get("kind", "task"),
            payload=data.get("payload"),
            status=data.get("status", DEFAULT_TASK_STATUS),
        )

    def to_json(self) -> str:
        """Sérialise en chaîne JSON (utf-8, accents conservés)."""
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def from_json(cls, raw: str) -> "Task":
        """Reconstruit une tâche depuis une chaîne JSON."""
        return cls.from_dict(json.loads(raw))


def create_task(sender: str, target: str, kind: str = "task",
                payload: Any = None, task_id: Optional[str] = None,
                status: str = DEFAULT_TASK_STATUS) -> Task:
    """Construit une tâche A2A en validant les champs critiques.

    Lève ValueError si sender/target/kind sont absents ou vides :
    une tâche sans expéditeur ni cible connus ne peut pas être routée.
    """
    if not isinstance(sender, str) or not sender.strip():
        raise ValueError("sender doit être une chaîne non vide")
    if not isinstance(target, str) or not target.strip():
        raise ValueError("target doit être une chaîne non vide")
    if not isinstance(kind, str) or not kind.strip():
        raise ValueError("kind doit être une chaîne non vide")
    return Task(
        task_id=task_id or uuid.uuid4().hex[:16],
        sender=sender,
        target=target,
        kind=kind,
        payload=payload,
        status=status or DEFAULT_TASK_STATUS,
    )


def parse_task(data: Any) -> Optional[Task]:
    """Valide/normalise une tâche A2A (dict ou chaîne JSON).

    Retourne une Task ou None si invalide (sender/target absents ou
    non-chaînes). Ne lève jamais — même contrat que parse_message.
    """
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except Exception:
            return None
    if not isinstance(data, dict):
        return None
    for key in ("sender", "target"):
        val = data.get(key)
        if not isinstance(val, str) or not val.strip():
            return None
    try:
        return Task.from_dict(data)
    except Exception:
        return None


# ── Soumission & publication ──────────────────────────────────

def submit_task(registry: A2ARegistry, task: Any) -> dict:
    """Valide une tâche A2A contre l'annuaire puis l'enregistre.

    Accepte une Task ou un dict (sérialisé). Rejeté (retour clair, rien
    n'est enregistré) si :
      - sender n'est pas enregistré dans l'annuaire,
      - target n'est pas enregistrée dans l'annuaire (Trust=0 : on ne
        confie jamais une tâche à un agent inconnu).
    Ne lève jamais — même contrat que GroupChat.
    """
    if not isinstance(registry, A2ARegistry):
        raise TypeError(f"registry doit être un A2ARegistry, pas {type(registry)}")
    if isinstance(task, dict):
        task = parse_task(task)
    if not isinstance(task, Task):
        return {"ok": False, "error": f"tâche invalide (attendu Task ou dict, reçu {type(task)})"}
    if not registry.has(task.sender):
        return {"ok": False, "error": f"sender '{task.sender}' inconnu de l'annuaire A2A"}
    if not registry.has(task.target):
        return {"ok": False, "error": f"target '{task.target}' inconnu de l'annuaire A2A"}
    with registry._lock:
        registry._tasks[task.task_id] = task.to_dict()
    return {"ok": True, "task": task.to_dict()}


def publish_task(bus: EventBus, task: Any) -> dict:
    """Publie une tâche A2A sur le bus en tant que message 'a2a.task'.

    Le payload est le dict de la tâche (sérialisable JSON), donc le message
    {id, type, payload, ts} traverse le bus local comme le transport réseau
    sans perte. Retourne le message construit par make_message.
    """
    if not isinstance(bus, EventBus):
        raise TypeError(f"bus doit être un EventBus, pas {type(bus)}")
    if isinstance(task, dict):
        task = parse_task(task)
    if not isinstance(task, Task):
        raise TypeError(f"task doit être une Task, pas {type(task)}")
    message = make_message(EVENT_TASK, task.to_dict())
    bus.emit(EVENT_TASK, message)
    return message
