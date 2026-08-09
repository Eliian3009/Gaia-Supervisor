"""
kernel/group_chat.py — Pattern Group Chat (Volume 13) : salon multi-agents.

Collaboration concurrente & consensus (voir docs/roadmap/volet-02-orchestration.md) :
  - salon de discussion horodaté : participants (rôles), messages {agent, text, ts}
  - vote majoritaire           : un agent = une voix
  - consensus pondéré          : chaque agent pèse un poids (weight > 0)
  - arbitre                    : tranche les égalités (agent nommé, ex 'arbitre')
  - anti-bruit                 : plafond de messages par tour (défaut 10)

Le salon publie sur le bus d'événements :
  - 'groupchat.message' : à chaque post accepté  (data = {chat, id, agent, text, ts, role})
  - 'groupchat.vote'    : à chaque décision      (data = résultat complet du vote)

Contrat :
  - post() exige un participant déclaré (add_participant) — retour clair sinon.
  - vote() est ouvert (l'arbitre peut voter sans être participant).
  - Tout rejet retourne {"ok": False, "error": "..."} — ne lève jamais.

Utilisation:
    chat = GroupChat(name="conseil", arbiter="arbitre", max_messages_per_round=10)
    chat.add_participant("alpha", role="architecte")
    chat.post("alpha", "je propose X")
    chat.vote("choisir X", {"alpha": True, "beta": False, "gamma": True})
"""

import threading
import time
import uuid
from typing import Optional

from .eventbus import EventBus, get_bus

DEFAULT_ARBITER = "arbitre"
DEFAULT_MAX_MESSAGES_PER_ROUND = 10


class GroupChat:
    """Salon de discussion multi-agents avec vote et consensus (Volume 13)."""

    def __init__(
        self,
        name: str = "salon",
        arbiter: Optional[str] = DEFAULT_ARBITER,
        max_messages_per_round: int = DEFAULT_MAX_MESSAGES_PER_ROUND,
        arbiter_default: Optional[bool] = None,
        bus: Optional[EventBus] = None,
    ):
        """
        name                   : nom du salon (préfixe des événements bus).
        arbiter                : agent qui tranche les égalités ('arbitre' par défaut).
        max_messages_per_round : plafond anti-bruit par tour (défaut 10).
        arbiter_default        : préférence de l'arbitre si égalité et qu'il n'a pas voté
                                 (None -> l'arbitre tranche 'non' par défaut).
        bus                    : bus d'événements (singleton global par défaut).
        """
        self.name = name
        self.arbiter = arbiter
        self.max_messages_per_round = int(max_messages_per_round)
        self.arbiter_default = arbiter_default
        self.bus = bus if bus is not None else get_bus()

        self._participants: dict[str, Optional[str]] = {}  # agent -> rôle
        self._messages: list[dict] = []                    # ordre d'arrivée
        self._decisions: list[dict] = []                   # trace des votes
        self._round_count = 0                              # messages ce tour
        self._lock = threading.RLock()

    # ── Participants ──────────────────────────────────────────

    def add_participant(self, agent: str, role: Optional[str] = None) -> dict:
        """Ajoute un participant au salon (rôle optionnel)."""
        with self._lock:
            if not isinstance(agent, str) or not agent.strip():
                return {"ok": False, "error": "nom d'agent invalide"}
            self._participants[agent] = role
            return {"ok": True, "agent": agent, "role": role}

    def remove_participant(self, agent: str) -> dict:
        """Retire un participant du salon."""
        with self._lock:
            if agent not in self._participants:
                return {"ok": False, "error": f"agent '{agent}' absent du salon '{self.name}'"}
            role = self._participants.pop(agent)
            return {"ok": True, "agent": agent, "role": role}

    def participants(self) -> dict:
        """Copie du mapping agent -> rôle."""
        with self._lock:
            return dict(self._participants)

    def is_participant(self, agent: str) -> bool:
        """L'agent est-il déclaré participant ?"""
        with self._lock:
            return agent in self._participants

    # ── Messages (salon) ──────────────────────────────────────

    def post(self, agent: str, text: str) -> dict:
        """Ajoute un message horodaté et publie 'groupchat.message'.

        Rejeté (retour clair, rien n'est publié) si :
          - l'agent n'est pas participant,
          - le texte est vide ou non-textuel,
          - le plafond anti-bruit du tour est atteint.
        """
        with self._lock:
            if agent not in self._participants:
                return {
                    "ok": False,
                    "error": f"agent '{agent}' n'est pas participant du salon '{self.name}'",
                }
            if not isinstance(text, str) or not text.strip():
                return {"ok": False, "error": "texte de message vide"}
            if self._round_count >= self.max_messages_per_round:
                return {
                    "ok": False,
                    "error": (
                        f"plafond anti-bruit atteint : {self.max_messages_per_round} "
                        f"messages max par tour (new_round() pour ouvrir un tour)"
                    ),
                    "max_messages_per_round": self.max_messages_per_round,
                }
            message = {
                "id": uuid.uuid4().hex[:8],
                "agent": agent,
                "text": text,
                "ts": time.time(),
                "role": self._participants.get(agent),
            }
            self._messages.append(message)
            self._round_count += 1

        self.bus.emit("groupchat.message", {"chat": self.name, **message})
        return {"ok": True, "message": message}

    def new_round(self) -> dict:
        """Ouvre un nouveau tour : réinitialise le compteur anti-bruit."""
        with self._lock:
            self._round_count = 0
            return {"ok": True, "round_count": self._round_count}

    def messages_this_round(self) -> int:
        """Nombre de messages acceptés depuis le début du tour."""
        with self._lock:
            return self._round_count

    def transcript(self) -> list[dict]:
        """Historique complet, ordonné par arrivée (copie)."""
        with self._lock:
            return list(self._messages)

    def __len__(self) -> int:
        """Nombre total de messages acceptés (tous tours confondus)."""
        with self._lock:
            return len(self._messages)

    # ── Vote majoritaire ──────────────────────────────────────

    def vote(self, proposal: str, votes: dict) -> dict:
        """Décision majoritaire : un agent = une voix. Égalité -> arbitre.

        votes = {agent: bool}
        """
        return self._resolve(proposal, votes, weighted=False)

    # ── Consensus pondéré ─────────────────────────────────────

    def weighted_vote(self, proposal: str, votes: dict) -> dict:
        """Consensus pondéré : chaque agent pèse un poids.

        votes = {agent: {"vote": bool, "weight": nombre > 0}}
        La décision suit le poids total le plus fort ; égalité -> arbitre.
        """
        return self._resolve(proposal, votes, weighted=True)

    # ── Résolution interne ────────────────────────────────────

    def _resolve(self, proposal: str, votes: dict, weighted: bool) -> dict:
        if not isinstance(proposal, str) or not proposal.strip():
            return {"ok": False, "error": "proposition vide"}
        if not isinstance(votes, dict) or not votes:
            return {"ok": False, "error": "aucun vote fourni"}

        normalized: dict[str, dict] = {}
        for agent, v in votes.items():
            if weighted:
                if not isinstance(v, dict):
                    return {
                        "ok": False,
                        "error": (
                            f"vote pondéré de '{agent}' doit être "
                            f"{{'vote': bool, 'weight': nombre > 0}}"
                        ),
                    }
                vote_val, weight = v.get("vote"), v.get("weight")
                if not isinstance(vote_val, bool):
                    return {"ok": False, "error": f"vote de '{agent}' doit être booléen"}
                if isinstance(weight, bool) or not isinstance(weight, (int, float)) or weight <= 0:
                    return {"ok": False, "error": f"poids de '{agent}' doit être un nombre > 0"}
                normalized[agent] = {"vote": vote_val, "weight": float(weight)}
            else:
                if not isinstance(v, bool):
                    return {"ok": False, "error": f"vote de '{agent}' doit être booléen"}
                normalized[agent] = {"vote": v, "weight": 1.0}

        # L'arbitre a une voix décisive : son poids/vote n'est PAS compté dans le
        # scrutin (pas de double comptage) — il n'intervient qu'en cas d'égalité.
        arbiter_entry = normalized.pop(self.arbiter, None) if self.arbiter else None

        yes_weight = sum(e["weight"] for e in normalized.values() if e["vote"])
        no_weight = sum(e["weight"] for e in normalized.values() if not e["vote"])
        yes = sum(1 for e in normalized.values() if e["vote"])
        no = sum(1 for e in normalized.values() if not e["vote"])

        if yes_weight > no_weight:
            decision, winner, arbiter_used, arbiter_source = True, "majorite", False, None
        elif no_weight > yes_weight:
            decision, winner, arbiter_used, arbiter_source = False, "majorite", False, None
        else:
            decision, winner, arbiter_used, arbiter_source = self._arbitrate(arbiter_entry)

        result = {
            "ok": True,
            "chat": self.name,
            "proposal": proposal,
            "method": "pondere" if weighted else "majoritaire",
            "votes": normalized,
            "yes": yes,
            "no": no,
            "yes_weight": round(yes_weight, 6),
            "no_weight": round(no_weight, 6),
            "decision": decision,
            "winner": winner,
            "arbiter": self.arbiter,
            "arbiter_used": arbiter_used,
            "arbiter_source": arbiter_source,
            "ts": time.time(),
        }
        with self._lock:
            self._decisions.append(result)
        self.bus.emit("groupchat.vote", result)
        return result

    def _arbitrate(self, arbiter_entry: Optional[dict]) -> tuple:
        """Égalité : l'arbitre tranche — vote du scrutin, préférence configurée, sinon 'non'.

        Retourne (decision, winner, arbiter_used, source).
        """
        if arbiter_entry is not None:
            return arbiter_entry["vote"], "arbitre", True, "vote"
        if self.arbiter_default is not None:
            return self.arbiter_default, "arbitre", True, "defaut configure"
        return False, "arbitre", True, "defaut (non)"

    def decisions(self) -> list[dict]:
        """Trace complète des décisions (copie, ordre chronologique)."""
        with self._lock:
            return list(self._decisions)
