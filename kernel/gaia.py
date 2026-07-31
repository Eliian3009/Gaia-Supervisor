"""
kernel/gaia.py — Ga-ia : Agent IA du noyau Gaia-OS.
Tire parti de l'infrastructure : Ollama sur PC Puissance, dispatch sur Mini-PC.
"""

import time
import json
import uuid
import threading
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field

from .service import KernelService, ServiceState
from .node import get_node_registry, NodeRole
from .eventbus import get_bus
from .config import get as cfg
from .tool import get_tool_registry
from .kernel import get_kernel


@dataclass
class GaiaMessage:
    """Un message dans l'historique de Ga-ia."""
    role: str        # "system", "user", "assistant"
    content: str
    timestamp: float = field(default_factory=time.time)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])


@dataclass
class GaiaTask:
    """Une tâche que Ga-ia dispatche vers un nœud."""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    goal: str = ""
    target_node: str = ""
    status: str = "pending"   # pending → running → success/failed
    result: str = ""
    created: float = field(default_factory=time.time)


class GaiaAgent(KernelService):
    """Ga-ia : Agent IA central de Gaia-OS.
    
    Utilise Ollama sur le PC Puissance comme moteur de raisonnement.
    Orchestre les tâches entre les nœuds du cluster.
    
    Dépendances :
        - config (port Ollama, modèle, timeouts)
        - nodes (découverte des nœuds)
    """

    name = "gaia"
    depends = ["config"]

    # Limites pour éviter la croissance non bornée
    MAX_HISTORY = 50
    MAX_TASKS = 200

    def __init__(self):
        super().__init__()
        # Configuration chargée depuis gaia_common.cfg
        self._model: str = "gemma4:12b"
        self._ollama_host: str = "10.0.0.1"
        self._ollama_port: int = 11434
        self._ollama_timeout_connect: int = 2
        self._ollama_timeout_generate: int = 45
        self._ollama_timeout_chat: int = 90

        self._history: List[GaiaMessage] = []
        self._tasks: Dict[str, GaiaTask] = {}
        self._session_id: str = uuid.uuid4().hex[:12]
        self._thinking: bool = False
        self._auto_pilot: bool = False
        self._auto_thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()  # Protège _history, _tasks, _thinking
        self._ollama_reachable: bool = False
        self._last_ollama_check: float = 0.0
        self._ollama_check_ttl: float = 30.0  # Cache health check 30s
        self._system_prompt: str = ""

        # Références mises en cache
        self._node_registry = get_node_registry()
        self._tool_registry = get_tool_registry()
        self._kernel = get_kernel()

    # ── Cycle de vie ────────────────────────────────────────────

    def on_init(self):
        """Charge toute la configuration depuis gaia_common.cfg."""
        self._model = cfg("ollama_model", self._model)
        self._ollama_host = cfg("ollama_host", self._ollama_host)
        self._ollama_port = cfg("ollama_port", self._ollama_port)
        self._ollama_timeout_connect = cfg("ollama_timeout_connect", self._ollama_timeout_connect)
        self._ollama_timeout_generate = cfg("ollama_timeout_generate", self._ollama_timeout_generate)
        self._ollama_timeout_chat = cfg("ollama_timeout_chat", self._ollama_timeout_chat)

    def on_start(self):
        # Vérifier la connectivité Ollama (non-bloquant pour le démarrage)
        self._ollama_reachable = self._check_ollama()
        self._last_ollama_check = time.time()

        self.bus.emit("gaia.connected" if self._ollama_reachable else "gaia.warning", {
            "host": self._ollama_host,
            "port": self._ollama_port,
            "model": self._model,
            "reachable": self._ollama_reachable,
        })

        # Construire le prompt système dynamique
        self._build_system_prompt()

        # Découverte des nœuds
        self._node_registry.start_auto_discovery(interval=15.0)
        self.bus.emit("gaia.ready", {
            "ollama": self._ollama_reachable,
            "model": self._model,
            "nodes": list(self._node_registry.all().keys()),
        })

    def on_stop(self):
        self._auto_pilot = False
        if self._auto_thread and self._auto_thread.is_alive():
            self._auto_thread.join(timeout=5.0)
        self._node_registry.stop_auto_discovery()
        self.bus.emit("gaia.stopped", {})

    # ── Connexion Ollama ────────────────────────────────────────

    def _check_ollama(self) -> bool:
        """Ping l'API Ollama sur le PC Puissance (avec timeout config)."""
        try:
            import urllib.request
            url = f"http://{self._ollama_host}:{self._ollama_port}/api/tags"
            req = urllib.request.Request(url, method="GET")
            resp = urllib.request.urlopen(req, timeout=self._ollama_timeout_connect)
            return resp.status == 200
        except Exception:
            return False

    def _is_ollama_reachable_cached(self) -> bool:
        """Retourne le statut Ollama en cache (TTL 30s)."""
        now = time.time()
        if now - self._last_ollama_check > self._ollama_check_ttl:
            self._ollama_reachable = self._check_ollama()
            self._last_ollama_check = now
        return self._ollama_reachable

    def _ollama_request(self, endpoint: str, payload: dict, timeout: int) -> Optional[dict]:
        """Requête générique vers Ollama."""
        import urllib.request
        url = f"http://{self._ollama_host}:{self._ollama_port}{endpoint}"
        try:
            data = json.dumps(payload).encode()
            req = urllib.request.Request(
                url, data=data, headers={"Content-Type": "application/json"}
            )
            resp = urllib.request.urlopen(req, timeout=timeout)
            return json.loads(resp.read().decode())
        except Exception as e:
            self._log(f"Ollama {endpoint} error: {e}")
            return None

    def _ollama_generate(self, prompt: str, system: str = None,
                         temperature: float = 0.3) -> Optional[str]:
        """Appelle Ollama en génération (non-streaming)."""
        payload = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if system:
            payload["system"] = system
        result = self._ollama_request("/api/generate", payload, self._ollama_timeout_generate)
        return result.get("response", "") if result else None

    def _ollama_chat(self, messages: List[dict],
                     temperature: float = 0.3) -> Optional[str]:
        """Appelle Ollama en mode chat."""
        payload = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        result = self._ollama_request("/api/chat", payload, self._ollama_timeout_chat)
        if result:
            return result.get("message", {}).get("content", "")
        return None

    # ── Prompt système ──────────────────────────────────────────

    def _build_system_prompt(self):
        """Construit le prompt système de Ga-ia basé sur les nœuds RÉELLEMENT découverts."""
        nodes = self._node_registry.all()
        node_lines = []
        for name, node in nodes.items():
            role_str = node.role.value if node.role else "unknown"
            caps = ", ".join(node.capabilities) if node.capabilities else "aucune"
            node_lines.append(f"- {name} ({node.ip}) — {role_str} — Capacités: {caps}")

        nodes_desc = "\n".join(node_lines) if node_lines else "Aucun nœud découvert"

        prompt = f"""Tu es Ga-ia, l'intelligence artificielle du système Gaia-OS.

Tu es le cerveau d'un cluster composé de :
{nodes_desc}

Tu peux :
- Raisonner sur les événements système (event bus)
- Dispatcher des tâches vers le nœud le plus adapté selon ses capacités
- Analyser le status des services et proposer des actions
- Répondre aux questions de l'utilisateur
- Appeler des outils enregistrés (tool registry)

Règles :
- Sois concise et précise
- Si une tâche nécessite un nœud spécifique, précise-le (nom exact du nœud)
- Propose des actions, ne les exécute pas sans confirmation
- Tu peux consulter l'historique de tes sessions précédentes
- Utilise les outils disponibles quand pertinent"""
        self._system_prompt = prompt
        # Remplacer l'historique par le nouveau system prompt (évite les doublons)
        with self._lock:
            self._history = [GaiaMessage(role="system", content=prompt)]
            self._trim_history()

    def _trim_history(self):
        """Maintient l'historique sous la limite MAX_HISTORY (garde system + derniers messages)."""
        if len(self._history) > self.MAX_HISTORY:
            # Garde le system prompt (index 0) + les MAX_HISTORY-1 derniers messages
            system_msg = self._history[0]
            self._history = [system_msg] + self._history[-(self.MAX_HISTORY - 1):]

    def _trim_tasks(self):
        """Supprime les vieilles tâches terminées si on dépasse MAX_TASKS."""
        if len(self._tasks) > self.MAX_TASKS:
            # Garde les tâches en cours + les plus récentes terminées
            pending = {k: v for k, v in self._tasks.items() if v.status in ("pending", "running")}
            completed = {k: v for k, v in self._tasks.items() if v.status not in ("pending", "running")}
            # Trie completed par date décroissante
            sorted_completed = sorted(completed.items(), key=lambda x: x[1].created, reverse=True)
            keep_completed = dict(sorted_completed[:self.MAX_TASKS - len(pending)])
            self._tasks = {**pending, **keep_completed}

    # ── Raisonnement ────────────────────────────────────────────

    def reason(self, user_input: str, context: dict = None) -> str:
        """Point d'entrée principal : l'utilisateur parle à Ga-ia.
        
        1. Ajoute le message à l'historique (thread-safe)
        2. Appelle Ollama
        3. Ajoute la réponse à l'historique
        4. Retourne la réponse
        """
        with self._lock:
            if self._thinking:
                return "Déjà en cours de réflexion, veuillez patienter."
            self._thinking = True

        self.bus.emit("gaia.thinking", {"input": user_input[:80]})

        # Ajouter le message utilisateur
        with self._lock:
            self._history.append(GaiaMessage(role="user", content=user_input))
            self._trim_history()

        # Construire les messages pour Ollama (system + derniers messages)
        with self._lock:
            msgs = [{"role": m.role, "content": m.content} for m in self._history[-10:]]

        # Ajouter le contexte système si fourni (injecté dans le dernier message user ou system)
        if context:
            ctx_str = json.dumps(context, indent=2, ensure_ascii=False)[:2000]
            msgs.append({"role": "system", "content": f"Contexte actuel :\n{ctx_str}"})

        # Appeler Ollama
        response = self._ollama_chat(msgs)

        if response:
            with self._lock:
                self._history.append(GaiaMessage(role="assistant", content=response))
                self._trim_history()
        else:
            response = "Je n'ai pas pu joindre mon moteur de raisonnement (Ollama)."

        self.bus.emit("gaia.response", {"response": response[:80]})
        with self._lock:
            self._thinking = False
        return response

    # ── Auto-pilot ──────────────────────────────────────────────

    def start_auto_pilot(self, interval: float = 60.0):
        """Mode autonome : Ga-ia analyse le système périodiquement."""
        with self._lock:
            if self._auto_pilot:
                return
            self._auto_pilot = True
            self._auto_thread = threading.Thread(
                target=self._auto_pilot_loop,
                args=(interval,),
                daemon=True,
                name="gaia-autopilot",
            )
            self._auto_thread.start()
        self.bus.emit("gaia.autopilot.started", {"interval": interval})

    def stop_auto_pilot(self):
        with self._lock:
            self._auto_pilot = False

    def _auto_pilot_loop(self, interval: float):
        while True:
            with self._lock:
                if not self._auto_pilot:
                    break
            try:
                status = self._kernel.status()
                if status["services"]["failed"] > 0:
                    failed = self._kernel.registry.failed()
                    for svc in failed:
                        self.bus.emit("gaia.autopilot.alert", {
                            "service": svc.name,
                            "state": svc.state.value,
                        })
                        with self._lock:
                            self._history.append(GaiaMessage(
                                role="system",
                                content=f"[AUTO] Service {svc.name} en échec"
                            ))
                            self._trim_history()
            except Exception as e:
                self._log(f"Auto-pilot error: {e}")
            time.sleep(interval)

    # ── Dispatch de tâches ──────────────────────────────────────

    def dispatch_task(self, goal: str, preferred_node: str = None) -> dict:
        """Dispatche une tâche vers le meilleur nœud selon ses capacités.
        
        - Si un nœud est préféré et existe, l'utilise
        - Sinon, détermine le meilleur nœud selon les capacités déclarées
        """
        nodes = self._node_registry.all()

        # Déterminer la cible
        target = preferred_node
        if not target or target not in nodes:
            target = self._best_node_for(goal)

        if target not in nodes:
            return {"error": f"Nœud cible '{target}' introuvable", "status": "failed"}

        task = GaiaTask(goal=goal, target_node=target)
        with self._lock:
            self._tasks[task.id] = task
            task.status = "running"
            self._trim_tasks()

        # Émettre l'ordre sur le bus pour que le nœud cible l'exécute
        self.bus.emit("gaia.task.dispatched", {
            "task_id": task.id,
            "goal": goal,
            "node": target,
            "source": "vm-gaia",
        })

        # NOTE: L'exécution réelle est déléguée au nœud cible via l'event bus.
        # Ce service ne fait que l'orchestration. Le nœud cible doit écouter
        # "gaia.task.dispatched" et répondre sur "gaia.task.result".
        return {"task_id": task.id, "node": target, "status": "dispatched"}

    def _best_node_for(self, goal: str) -> str:
        """Détermine le meilleur nœud pour une tâche selon ses capacités déclarées."""
        goal_lower = goal.lower()
        nodes = self._node_registry.all()

        # Scoring simple basé sur les capacités et le rôle
        best_node = None
        best_score = -1

        for name, node in nodes.items():
            score = 0
            caps = [c.lower() for c in node.capabilities]

            # Rôle principal
            if node.role == NodeRole.COMPUTE and any(kw in goal_lower for kw in
                ["ia", "llm", "inference", "ollama", "gemma", "raisonnement", "compute", "modèle"]):
                score += 10
            elif node.role == NodeRole.SENSOR and any(kw in goal_lower for kw in
                ["camera", "capture", "presence", "face", "visage", "video", "audio", "micro"]):
                score += 10
            elif node.role == NodeRole.ORCHESTRATOR:
                score += 5  # Fallback pour orchestration

            # Capacités déclarées
            for cap in caps:
                if cap in goal_lower:
                    score += 3

            # Mots-clés génériques
            if any(kw in goal_lower for kw in ["gpu", "cuda", "rtx"]) and "gpu" in caps:
                score += 5

            if score > best_score:
                best_score = score
                best_node = name

        return best_node or (list(nodes.keys())[0] if nodes else "vm-gaia")

    def task_status(self, task_id: str) -> Optional[dict]:
        with self._lock:
            task = self._tasks.get(task_id)
        if not task:
            return None
        return {
            "id": task.id,
            "goal": task.goal,
            "node": task.target_node,
            "status": task.status,
            "result": task.result,
        }

    def tasks_list(self) -> list[dict]:
        with self._lock:
            return [
                {"id": t.id, "goal": t.goal[:60], "node": t.target_node, "status": t.status}
                for t in self._tasks.values()
            ]

    def update_task_result(self, task_id: str, status: str, result: str = ""):
        """Appelé par le nœud cible pour mettre à jour le résultat (via event bus handler)."""
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.status = status
                task.result = result
                self.bus.emit("gaia.task.updated", {"task_id": task_id, "status": status})

    # ── Status ───────────────────────────────────────────────────

    def health_check(self) -> dict:
        base = super().health_check()
        base.update({
            "model": self._model,
            "ollama_host": f"{self._ollama_host}:{self._ollama_port}",
            "ollama_reachable": self._is_ollama_reachable_cached(),  # Non-bloquant
            "thinking": self._thinking,
            "auto_pilot": self._auto_pilot,
            "history_len": len(self._history),
            "tasks": len(self._tasks),
            "session": self._session_id[:8],
        })
        return base

    # ── Tools ────────────────────────────────────────────────────

    def find_tool(self, query: str = "", category: str = None) -> list[dict]:
        """Cherche des outils dans le ToolRegistry."""
        tools = self._tool_registry.find(query, category)
        return [t.to_dict() for t in tools]

    def call_tool(self, name: str, **kwargs) -> dict:
        """Appelle un outil enregistré."""
        result = self._tool_registry.call(name, **kwargs)
        with self._lock:
            self._history.append(GaiaMessage(
                role="system",
                content=f"[TOOL] {name}(...) -> {'ok' if result.get('ok') else 'error: ' + result.get('error', '?')}"
            ))
            self._trim_history()
        return result

    def tool_status(self) -> dict:
        """Statut du registre d'outils."""
        return self._tool_registry.status()

    def status_dict(self) -> dict:
        return {
            "name": self.name,
            "state": self.state.value,
            "model": self._model,
            "ollama": f"{self._ollama_host}:{self._ollama_port}",
            "connected": self._is_ollama_reachable_cached(),
            "thinking": self._thinking,
            "auto_pilot": self._auto_pilot,
            "tasks": self.tasks_list(),
        }

    def _log(self, msg: str):
        """Log interne via event bus."""
        self.bus.emit("gaia.log", {"message": msg})


# Singleton thread-safe
_agent: Optional[GaiaAgent] = None
_agent_lock = threading.Lock()


def get_gaia_agent() -> GaiaAgent:
    global _agent
    with _agent_lock:
        if _agent is None:
            _agent = GaiaAgent()
    return _agent


def reset_gaia_agent():
    global _agent
    with _agent_lock:
        _agent = None