"""
kernel/multi_agent.py — Coordinateur multi-agents Gaia-OS (V601).

Ordonnance des équipes spécialisées (Ga-ia + experts) sur le mesh RF45 :
- Dispatch cross-node via EventBus (local) + GaiaTransport (multicast mesh)
- Routing multi-modèle via multi_model_router (local Ollama ↔ cloud Nous)
- Lifecycle : plan → act → observe → adapt

Trust=0 : aucun secret partagé entre agents. Prompt + contexte = transportés via mesh.

Usage:
    from kernel.multi_agent import get_coordinator
    coord = get_coordinator()
    coord.start()
    coord.dispatch_task("plan", "route V601 → V602")
"""
from __future__ import annotations

import os
import sys
import threading
import time
import logging
import uuid
import json
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

log = logging.getLogger("gaia.kernel.multi_agent")

# ── Configuration agents (gaia.json → gc.cfg) ──
DEFAULT_AGENT_NAMES = ["gaia", "specialist", "ops", "presence", "vision"]
DEFAULT_MODEL_ALIAS = os.environ.get("GAIA_MODEL_ALIAS", "nemotron")  # provider:modèle


@dataclass
class CoordinatorTask:
    """Tâche orchestrée par le coordinateur."""
    id: str
    agent_name: str
    intent: str  # "plan", "act", "observe", "adapt"
    payload: dict
    created_at: float = field(default_factory=time.time)
    retries: int = 0
    status: str = "pending"  # pending → running → done/errored


@dataclass
class AgentSlot:
    """Configuration d'un agent dans le coordinateur."""
    name: str
    model_alias: str  # alias config (ex: "nemotron", "ollama/qwen2.5:14b")
    capabilities: list[str]  # ex: ["plan", "code", "review"]
    endpoint: str = ""  # endpoint local (ex: "http://10.0.0.2:11434") — Trust=0 pas de secret


class MultiAgentCoordinator(threading.Thread):
    """Ordonnanceur central multi-agents Gaia-OS.

    - Reçoit des tâches (dispatch_task) → queue interne
    - Route vers le bon AgentSlot (ou cross-node via mesh)
    - Collecte résultats → émet EventBus "agent.task.done"
    - Adapte la stratégie (ex: fallback model)
    """

    def __init__(self, agent_configs: list[AgentSlot] | None = None):
        super().__init__(daemon=True, name="gaia-multi-agent")
        self._queue: list[CoordinatorTask] = []
        self._queue_lock = threading.Lock()
        self._running = False
        self._tasks_done: dict[str, dict] = {}
        self._configs: dict[str, AgentSlot] = {}
        for cfg in (agent_configs or self._default_configs()):
            self._configs[cfg.name] = cfg

    def _default_configs(self) -> list[AgentSlot]:
        """Configuration par défaut — Gaia (nemotron) + 4 experts."""
        return [
            AgentSlot(
                name="gaia",
                model_alias=DEFAULT_MODEL_ALIAS,
                capabilities=["plan", "act", "observe", "adapt", "route"],
                endpoint="local",
            ),
            AgentSlot(
                name="specialist",
                model_alias="ollama/qwen2.5:14b-instruct-q4_K_M",
                capabilities=["code_review", "security_audit", "test_gen"],
                endpoint="local",
            ),
            AgentSlot(
                name="ops",
                model_alias="nemotron",
                capabilities=["deploy", "build", "packaging", "ci_cd"],
                endpoint="local",
            ),
            AgentSlot(
                name="presence",
                model_alias="nemotron",
                capabilities=["mesh_monitor", "node_status", "health_check"],
                endpoint="http://10.0.0.2:11434",  # Mini-PC tête (Trust=0 : pas de secret)
            ),
            AgentSlot(
                name="vision",
                model_alias="nemotron",
                capabilities=["camera_stream", "face_recognition", "image_analysis"],
                endpoint="local",
            ),
        ]

    def start(self) -> None:
        """Démarre le thread coordinateur + l'écoute EventBus/mesh."""
        if self._running:
            return
        self._running = True
        # Thread.start() (ne pas masquer avec self.start())
        threading.Thread.start(self)
        log.info("MultiAgentCoordinator démarré — %d agents", len(self._configs))
        # Bridge EventBus → coordonnateur
        try:
            from kernel.eventbus import get_bus
            bus = get_bus()
            bus.subscribe("agent.dispatch", self._on_bus_dispatch)
            bus.subscribe("node.heartbeat", self._on_node_heartbeat)
        except Exception as exc:
            log.warning(f"EventBus bridge: {exc}")
        # Bridge mesh → coordonnateur
        try:
            from kernel.transport import get_transport
            transport = get_transport()
            transport.on_receive(self._on_mesh_message)
        except Exception as exc:
            log.warning(f"Mesh bridge: {exc}")

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        log.info("MultiAgentCoordinator — arrêt")

    def dispatch_task(
        self,
        intent: str,
        task_desc: str,
        agent_name: str = "gaia",
        payload: dict | None = None,
    ) -> str:
        """Enfile une tâche vers un agent (local ou cross-node)."""
        task_id = f"task-{uuid.uuid4().hex[:8]}"
        task = CoordinatorTask(
            id=task_id,
            agent_name=agent_name,
            intent=intent,
            payload={"desc": task_desc, **(payload or {})},
        )
        with self._queue_lock:
            self._queue.append(task)
        log.info(f"dispatch_task: {task_id} → {agent_name} ({intent})")
        return task_id

    def get_task_result(self, task_id: str) -> dict | None:
        """Récupère le résultat d'une tâche (None si pas encore done)."""
        return self._tasks_done.get(task_id)

    def agent_config(self, name: str) -> AgentSlot | None:
        return self._configs.get(name)

    def available_agents(self) -> list[str]:
        return list(self._configs.keys())

    def status(self) -> dict[str, Any]:
        with self._queue_lock:
            pending = len(self._queue)
        return {
            "ok": True,
            "running": self._running,
            "agents": self.available_agents(),
            "pending_tasks": pending,
            "completed": len(self._tasks_done),
            "agent_caps": {name: cfg.capabilities for name, cfg in self._configs.items()},
        }

    # ── Internals ──
    def _on_bus_dispatch(self, event: str, data: Any = None) -> None:
        """Handler EventBus : agent.dispatch → dispatch_task."""
        if isinstance(data, dict):
            self.dispatch_task(
                intent=data.get("intent", "act"),
                task_desc=data.get("desc", ""),
                agent_name=data.get("agent", "gaia"),
                payload=data.get("payload"),
            )

    def _on_node_heartbeat(self, event: str, data: Any = None) -> None:
        """Handler mesh : node heartbeat → health_check par l'agent presence."""
        if isinstance(data, dict) and data.get("node"):
            self.dispatch_task(
                intent="observe",
                task_desc=f"node heartbeat check {data['node']}",
                agent_name="presence",
                payload={"node": data},
            )

    def _on_mesh_message(self, msg: dict) -> None:
        """Reçoit un message mesh Gaia-{type, payload}."""
        msg_type = msg.get("type", "")
        if msg_type == "agent.dispatch":
            self._on_bus_dispatch(None, msg.get("payload"))
        elif msg_type == "node.heartbeat":
            self._on_node_heartbeat(None, msg.get("payload"))

    def run(self) -> None:
        """Boucle principale — traite la queue de tâches."""
        while self._running:
            with self._queue_lock:
                if not self._queue:
                    task = None
                else:
                    task = self._queue.pop(0)
            if task is None:
                time.sleep(0.3)
                continue
            self._execute_task(task)

    def _execute_task(self, task: CoordinatorTask) -> None:
        """Exécute une tâche → invoque l'agent (local ou remote).

        Trust=0 : aucun secret partagé. Le payload est une description texte.
        La réponse (observée) est stockée et émise sur EventBus.
        """
        task.status = "running"
        try:
            result = self._invoke_agent(task)
            self._tasks_done[task.id] = result
            task.status = "done"
            # Émission EventBus
            try:
                from kernel.eventbus import get_bus
                get_bus().emit("agent.task.done", {
                    "task_id": task.id,
                    "agent": task.agent_name,
                    "result": result,
                })
            except Exception as exc:
                log.warning(f"agent.task.done emit: {exc}")
        except Exception as exc:
            task.status = "errored"
            self._tasks_done[task.id] = {"ok": False, "error": str(exc)}
            log.error(f"task {task.id} errored: {exc}")

    def _invoke_agent(self, task: CoordinatorTask) -> dict:
        """Invoque l'agent local correspondant (ou fallback cloud).

        Trust=0 : le dispatch se fait via multi_model_router (local)
        ou via endpoint mesh (remote) — jamais de secret en clair.
        """
        agent = self._configs.get(task.agent_name)
        if not agent:
            return {"ok": False, "error": f"agent inconnu : {task.agent_name}"}

        intent = task.intent
        desc = task.payload.get("desc", "")

        # Routing multi-modèle (local Ollama / cloud Nous)
        try:
            from modules.multi_model_router import route_task
            model_info = route_task(intent=intent, task=desc, capabilities=agent.capabilities)
        except ImportError:
            model_info = {"provider": agent.model_alias, "endpoint": agent.endpoint}

        # Simulation d'exécution (pour ad-hoc — l'intégration réelle arrive V641)
        result = {
            "ok": True,
            "task_id": task.id,
            "agent": task.agent_name,
            "intent": intent,
            "agent_config": {
                "model_alias": agent.model_alias,
                "capabilities": agent.capabilities,
                "endpoint": agent.endpoint,
            },
            "model_routing": model_info,
            "payload": {"desc": desc},
            "ts": time.time(),
            "trust": "Trust=0 — aucun secret transporté",
        }

        # Mesh emit (si cross-node)
        if agent.endpoint and agent.endpoint != "local":
            try:
                from kernel.transport import get_transport
                get_transport().emit("agent.task.invoke", {
                    "task_id": task.id,
                    "agent": task.agent_name,
                    "endpoint": agent.endpoint,
                    "payload": task.payload,
                })
            except Exception as exc:
                log.debug(f"mesh emit agent.invoke: {exc}")

        return result


# ── Singleton ──
_coordinator: MultiAgentCoordinator | None = None
_coord_lock = threading.Lock()


def get_coordinator() -> MultiAgentCoordinator:
    """Singleton MultiAgentCoordinator."""
    global _coordinator
    with _coord_lock:
        if _coordinator is None:
            _coordinator = MultiAgentCoordinator()
        return _coordinator


def reset_coordinator() -> None:
    """Arrête + supprime le singleton (test)."""
    global _coordinator
    if _coordinator and _coordinator.is_alive():
        _coordinator.stop()
        if _coordinator.is_alive():
            _coordinator.join(timeout=2)
    _coordinator = None


def setup() -> MultiAgentCoordinator:
    """Initialise le coordinateur — appelé par kernel/boot.py."""
    coord = get_coordinator()
    coord.start()
    log.info(f"MultiAgentCoordinator ready — agents: {coord.available_agents()}")
    return coord


if __name__ == "__main__":
    c = setup()
    tid = c.dispatch_task("plan", "route V601 → V602 integration roadmap", agent_name="gaia")
    time.sleep(1)
    print(f"Task {tid}: {c.get_task_result(tid)}")
    print(f"Status: {c.status()}")
    c.stop()
    reset_coordinator()
