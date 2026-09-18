"""
kernel/gaia.py — Ga-ia : Agent IA du noyau Gaia-OS.
Tire parti de l'infrastructure : Ollama sur PC Puissance, dispatch sur Mini-PC.
"""

import time
import json
import re
import uuid
import threading
from typing import Any, Callable, Optional
from dataclasses import dataclass, field

from .service import KernelService, ServiceState
from .node import get_node_registry, NodeRole
from .eventbus import get_bus
from .config import get as cfg


# ── Dispatcher (Volume 5) : priorités & routage ─────────────────
PRIORITY_CRITICAL = "P0"   # critique — traité avant tout P1
PRIORITY_NORMAL = "P1"     # normal (défaut)

_PRIORITY_ORDER = {PRIORITY_CRITICAL: 0, PRIORITY_NORMAL: 1}

# Routage par type de tâche : type → rôle de nœud cible.
# Règles Volume 5 : IA/LLM → compute (pc-puissance) ;
#                   capture/face/présence → head (mini-pc).
GAIA_TYPE_ROUTES = {
    "llm": "compute",
    "inference": "compute",
    "compute": "compute",
    "reasoning": "compute",
    "capture": "head",
    "vision": "head",
    "face": "head",
    "presence": "head",
    "sensor": "head",
}

# Détection du type de tâche depuis le goal (si task_type non précisé).
# Premier tuple qui matche gagne ; ordre volontairement identique à
# l'ancien _best_node_for (IA d'abord, puis capture).
_GOAL_TYPE_KEYWORDS = [
    (("ia", "llm", "inference", "ollama", "gemma", "qwen", "nemotron",
      "raisonnement", "compute", "texte", "chat", "analyse"), "llm"),
    (("capture", "camera", "caméra", "photo", "video"), "capture"),
    (("face", "visage", "reconnaissance faciale", "reco"), "face"),
    (("presence", "présence", "mouvement", "capteur", "sensor"), "presence"),
]


@dataclass
class GaiaMessage:
    """Un message dans l'historique de Ga-ia."""
    role: str        # "system", "user", "assistant"
    content: str
    timestamp: float = field(default_factory=time.time)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])


@dataclass
class GaiaTask:
    """Une tâche que Ga-ia dispatche vers un nœud (Volume 5).

    Cycle : pending → running → success/failed (avec retry backoff).
    Priorités : P0 (critique) > P1 (normal, défaut).
    """
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    goal: str = ""
    target_node: str = ""
    status: str = "pending"   # pending → running → success/failed
    result: str = ""
    created: float = field(default_factory=time.time)
    # Volume 5 : priorité, type (routage), retry/backoff, timeout
    priority: str = PRIORITY_NORMAL
    task_type: str = "llm"
    attempts: int = 0
    max_attempts: int = 3
    timeout: Optional[float] = None
    error: str = ""
    started: float = 0.0
    finished: float = 0.0


class GaiaAgent(KernelService):
    """Ga-ia : Agent IA central de Gaia-OS.
    
    Utilise Ollama sur le PC Puissance (10.0.0.1:11434) comme moteur
    de raisonnement. Orchestre les tâches entre les nœuds du cluster.
    
    Dépendances :
        - config (port Ollama, modèle)
        - nodes (découverte des nœuds)
    """

    name = "gaia"
    depends = ["config"]

    def __init__(self):
        super().__init__()
        # NORME: pas de modele/IP en dur — lus depuis la config (source unique)
        try:
            from core.gaia_common import CHAT_MODEL_DEFAULT, cfg, ollama_host_port

            self._model: str = cfg("chat_model", CHAT_MODEL_DEFAULT)
            host, port = ollama_host_port()
            self._ollama_host: str = host
            self._ollama_port: int = port
        except Exception:
            self._model = "hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M"
            self._ollama_host = "127.0.0.1"
            self._ollama_port = 11434
        self._history: list[GaiaMessage] = []
        self._history_max: int = 100  # fenêtre glissante (revue P1-3)
        self._tasks: dict[str, GaiaTask] = {}
        self._session_id: str = uuid.uuid4().hex[:12]
        self._thinking: bool = False
        self._auto_pilot: bool = False
        self._auto_thread: Optional[threading.Thread] = None
        # ── Dispatcher (Volume 5) ────────────────────────────────
        self._queue: list[GaiaTask] = []   # file prioritaire P0 → P1
        self._lock = threading.Lock()
        self._executor: Optional[Callable[[GaiaTask], Any]] = None  # hook injectable
        # Retry/backoff/timeout — config (défauts documentés, jamais en dur)
        self._default_timeout = self._cfg_float("task_timeout", 30.0)
        self._max_attempts = max(1, int(self._cfg_float("task_max_attempts", 3.0)))
        self._backoff_base = self._cfg_float("task_backoff_base", 1.0)  # 1s, 2s, 4s

    @staticmethod
    def _cfg_float(key: str, default: float) -> float:
        """Lit une config numérique (kernel.config → gaia_common → défaut)."""
        try:
            return float(cfg(key, default))
        except (TypeError, ValueError):
            return float(default)

    # ── Cycle de vie ────────────────────────────────────────────

    def on_init(self):
        from core.gaia_common import CHAT_MODEL_DEFAULT, cfg, ollama_host_port

        self._model = cfg("chat_model", self._model or CHAT_MODEL_DEFAULT)
        host, port = ollama_host_port()
        self._ollama_host = host
        self._ollama_port = port

    def on_start(self):
        # Vérifier la connectivité Ollama
        ok = self._check_ollama()
        if ok:
            self.bus.emit("gaia.connected", {
                "host": self._ollama_host,
                "model": self._model,
            })
        else:
            self.bus.emit("gaia.warning", {
                "message": f"Ollama injoignable sur {self._ollama_host}:{self._ollama_port}"
            })

        # Construire le prompt système
        self._build_system_prompt()

        # Découverte des nœuds
        nodes = get_node_registry()
        nodes.start_auto_discovery(interval=15.0)
        self.bus.emit("gaia.ready", {
            "ollama": ok,
            "model": self._model,
            "nodes": list(nodes.all().keys()),
        })

    def on_stop(self):
        self._auto_pilot = False
        nodes = get_node_registry()
        nodes.stop_auto_discovery()
        self.bus.emit("gaia.stopped", {})

    # ── Connexion Ollama ────────────────────────────────────────

    def _check_ollama(self) -> bool:
        """Ping l'API Ollama sur le PC Puissance."""
        try:
            import urllib.request
            url = f"http://{self._ollama_host}:{self._ollama_port}/api/tags"
            resp = urllib.request.urlopen(url, timeout=3)
            return resp.status == 200
        except Exception:
            return False

    def _ollama_generate(self, prompt: str, system: str = None,
                         temperature: float = 0.3) -> Optional[str]:
        """Appelle Ollama en génération (non-streaming)."""
        import urllib.request
        url = f"http://{self._ollama_host}:{self._ollama_port}/api/generate"
        payload = {
            "model": self._model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if system:
            payload["system"] = system

        try:
            data = json.dumps(payload).encode()
            req = urllib.request.Request(url, data=data,
                headers={"Content-Type": "application/json"})
            resp = urllib.request.urlopen(req, timeout=60)
            result = json.loads(resp.read().decode())
            return result.get("response", "")
        except Exception as e:
            self._log(f"Ollama error: {e}")
            return None

    def _ollama_chat(self, messages: list[dict],
                     temperature: float = 0.3) -> Optional[str]:
        """Appelle Ollama en mode chat."""
        import urllib.request
        url = f"http://{self._ollama_host}:{self._ollama_port}/api/chat"
        payload = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        try:
            data = json.dumps(payload).encode()
            req = urllib.request.Request(url, data=data,
                headers={"Content-Type": "application/json"})
            resp = urllib.request.urlopen(req, timeout=120)
            result = json.loads(resp.read().decode())
            return result.get("message", {}).get("content", "")
        except Exception as e:
            self._log(f"Ollama chat error: {e}")
            return None

    # ── Prompt système ──────────────────────────────────────────

    def _build_system_prompt(self):
        """Construit le prompt système de Ga-ia avec le contexte complet."""
        nodes = get_node_registry()
        node_status = nodes.status()

        nodes_list = node_status.get("list") or []
        compute_ip = next((n["ip"] for n in nodes_list if n.get("role") == "compute"), cfg("self_ip", "10.0.0.1"))
        head_ip = next((n["ip"] for n in nodes_list if n.get("role") == "head"), cfg("peer_ip", "10.0.0.2"))

        prompt = f"""Tu es Ga-ia, l'intelligence artificielle du système Gaia-OS.

Tu orchestres un cluster RJ45 (2 nœuds, pas de VM) :

1. PC Puissance ({compute_ip}) — GPU RTX 4070 Ti 12 Go
   → Héberge Ollama (nemotron-nano:9b, qwen2.5, gemma)
   → Compute lourd, inference IA

2. Mini-PC ({head_ip}) — Ryzen 9 8845HS, Radeon 780M
   → Capture caméra, reconnaissance faciale, présence
   → Lien direct RJ45 uniquement (gateway {compute_ip})

Tu peux :
- Raisonner sur les événements système (event bus)
- Dispatcher des tâches vers le nœud le plus adapté
- Appeler les outils ToolRegistry (wifi_scan, agenda, etc.)
- Analyser le status des services et proposer des actions

Règles Trust=0 :
- Sois concise et précise
- Si une tâche nécessite un nœud spécifique, précise-le
- Propose des actions ; force/confirm_send exigent confirmation humaine
- Lien cluster = RJ45 only (pas de Wi-Fi entre les 2 PC)"""
        self._system_prompt = prompt
        # Ajouter en tête de l'historique
        self._history = [GaiaMessage(role="system", content=prompt)]

    # ── Raisonnement ────────────────────────────────────────────

    def reason(self, user_input: str, context: dict = None) -> str:
        """Point d'entrée principal : l'utilisateur parle à Ga-ia.
        
        1. Ajoute le message à l'historique
        2. Appelle Ollama
        3. Ajoute la réponse à l'historique
        4. Retourne la réponse
        """
        self._thinking = True
        self.bus.emit("gaia.thinking", {"input": user_input[:80]})

        # Ajouter le message utilisateur (sous verrou : _history partagé)
        with self._lock:
            self._history.append(GaiaMessage(role="user", content=user_input))
            self._history = self._history[-self._history_max:]

        # Contexte système TOUJOURS inclus + fenêtre glissante (ne pas perdre le prompt >10 msg)
        system_content = self._system_prompt
        if context:
            system_content += f"\n\nContexte actuel :\n{json.dumps(context, indent=2, ensure_ascii=False)[:1500]}"
        with self._lock:
            sys_msg = next((m for m in self._history if m.role == "system"), None)
            tail = [m for m in self._history if m is not sys_msg][-(self._history_max - 1):]
            ctx = ([sys_msg] if sys_msg else []) + tail
        msgs = [{"role": m.role,
                 "content": (system_content if m.role == "system" else m.content)}
                for m in ctx]

        # Appeler Ollama (hors verrou : réseau)
        try:
            response = self._ollama_chat(msgs)
        except Exception as e:
            response = f"[Erreur Ollama : {e}]"

        if response:
            with self._lock:
                self._history.append(GaiaMessage(role="assistant", content=response))
                self._history = self._history[-self._history_max:]
        else:
            response = "Je n'ai pas pu joindre mon moteur de raisonnement (Ollama)."

        self.bus.emit("gaia.response", {"response": response[:80]})
        self._thinking = False
        return response

    # ── Auto-pilot ──────────────────────────────────────────────

    def start_auto_pilot(self, interval: float = 60.0):
        """Mode autonome : queue goals + monitoring services (policy autonomous)."""
        if self._auto_pilot:
            return
        self._auto_pilot = True
        try:
            from core import autopilot as ap
            ap.enable(interval_sec=float(interval))
        except Exception:
            pass
        try:
            from modules.agent_loop import start_autonomy_thread
            start_autonomy_thread(role="head")
        except Exception:
            pass
        self._auto_thread = threading.Thread(
            target=self._auto_pilot_loop,
            args=(interval,),
            daemon=True,
        )
        self._auto_thread.start()
        self.bus.emit("gaia.autopilot.started", {"interval": interval, "policy": "autonomous"})

    def stop_auto_pilot(self):
        self._auto_pilot = False
        try:
            from core import autopilot as ap
            ap.disable()
        except Exception:
            pass
        try:
            from modules.agent_loop import stop_autonomy_thread
            stop_autonomy_thread()
        except Exception:
            pass

    def _auto_pilot_loop(self, interval: float):
        while self._auto_pilot:
            try:
                from core import autopilot as ap
                if not ap.is_enabled():
                    time.sleep(interval)
                    continue
                # Consume one goal via agent_loop tick
                try:
                    from modules.agent_loop import get_agent_loop
                    loop = get_agent_loop()
                    if loop:
                        tick_res = loop.tick()
                        if tick_res.get("ok") and not tick_res.get("skipped"):
                            self.bus.emit("gaia.autopilot.cycle", tick_res)
                except Exception as e:
                    self.bus.emit("gaia.autopilot.error", {"error": str(e)[:120]})

                # Alerts for failed services
                from .kernel import get_kernel
                k = get_kernel()
                status = k.status()
                if status["services"]["failed"] > 0:
                    failed = k.registry.failed()
                    for svc in failed:
                        self.bus.emit("gaia.autopilot.alert", {
                            "service": svc.name,
                            "state": svc.state.value,
                        })
                        self._history.append(GaiaMessage(
                            role="system",
                            content=f"[AUTO] Service {svc.name} en échec"
                        ))
                        self._history = self._history[-self._history_max:]
                        # Enqueue recovery goal once
                        try:
                            ap.enqueue_goal(f"Diagnostiquer service {svc.name}", priority=8)
                        except Exception:
                            pass
            except Exception:
                pass
            time.sleep(interval)

    # ── Dispatch de tâches (Volume 5) ───────────────────────────

    def dispatch_task(self, goal: str, preferred_node: str = None,
                      task_type: str = None, priority: str = PRIORITY_NORMAL,
                      timeout: Optional[float] = None,
                      max_attempts: Optional[int] = None) -> dict:
        """Dispatche une tâche : routage par type + retry backoff.

        Signature rétrocompatible : (goal, preferred_node=...) inchangés ;
        les nouveaux paramètres (Volume 5) sont optionnels — priorité
        P0/P1, type de tâche, timeout par tentative, nb max de tentatives.

        La tâche est routée vers le nœud adapté (IA/LLM → compute,
        capture/face/présence → head) puis exécutée immédiatement avec
        retry exponentiel (1s/2s/4s). Pour une exécution différée, voir
        enqueue_task() + process_queue() (file prioritaire).
        """
        nodes = get_node_registry()
        target = preferred_node
        if not target or not nodes.get(target):
            ttype = task_type or self._detect_task_type(goal)
            target = self._route_node(ttype, preferred_node)

        task = self._make_task(
            goal=goal, target_node=target,
            task_type=task_type or self._detect_task_type(goal),
            priority=priority, timeout=timeout, max_attempts=max_attempts,
        )
        # Événement historique conservé (abonnés "gaia.task.dispatched")
        self.bus.emit("gaia.task.dispatched", {
            "task_id": task.id, "goal": goal, "node": target,
            "priority": task.priority,
        })
        return self._run_task(task)

    def enqueue_task(self, goal: str, task_type: str = None,
                     priority: str = PRIORITY_NORMAL,
                     preferred_node: str = None,
                     timeout: Optional[float] = None,
                     max_attempts: Optional[int] = None) -> dict:
        """Ajoute une tâche à la file prioritaire (P0 traitée avant P1).

        Retourne le dict de la tâche ; l'exécution est déclenchée par
        process_queue().
        """
        nodes = get_node_registry()
        target = preferred_node
        ttype = task_type or self._detect_task_type(goal)
        if not target or not nodes.get(target):
            target = self._route_node(ttype, preferred_node)
        task = self._make_task(goal=goal, target_node=target, task_type=ttype,
                               priority=priority, timeout=timeout,
                               max_attempts=max_attempts)
        with self._lock:
            self._queue.append(task)
        self.bus.emit("gaia.task.queued", {
            "task_id": task.id, "goal": goal[:80], "node": target,
            "priority": task.priority,
        })
        return self._task_dict(task)

    def process_queue(self, limit: Optional[int] = None) -> dict:
        """Traite la file prioritaire (toutes les P0, puis les P1, FIFO).

        Retourne {processed, ok, failed, results}.
        """
        processed = ok = failed = 0
        results = []
        while True:
            if limit is not None and processed >= limit:
                break
            task = self._next_task()
            if task is None:
                break
            res = self._run_task(task)
            processed += 1
            results.append(res)
            if res.get("ok"):
                ok += 1
            else:
                failed += 1
        return {"processed": processed, "ok": ok, "failed": failed,
                "results": results}

    def _make_task(self, goal: str, target_node: str, task_type: str,
                   priority: str, timeout: Optional[float],
                   max_attempts: Optional[int]) -> GaiaTask:
        task = GaiaTask(goal=goal, target_node=target_node,
                        task_type=task_type, priority=priority,
                        timeout=timeout,
                        max_attempts=max_attempts or self._max_attempts)
        with self._lock:
            self._tasks[task.id] = task
        return task

    def _next_task(self) -> Optional[GaiaTask]:
        """Poppe la prochaine tâche : toutes les P0 avant les P1 (FIFO stable)."""
        with self._lock:
            for priority in _PRIORITY_ORDER:
                for task in self._queue:
                    if task.priority == priority:
                        self._queue.remove(task)
                        return task
        return None

    # ── Exécution avec retry / backoff ──────────────────────────

    def _run_task(self, task: GaiaTask) -> dict:
        """Exécute une tâche : jusqu'à max_attempts tentatives, backoff 1s/2s/4s.

        Retourne {ok, task_id, node, status, attempts, result|reply|tool|error}.
        """
        task.status = "running"
        task.started = time.time()
        self.bus.emit("gaia.task.started", {
            "task_id": task.id, "goal": task.goal[:80],
            "node": task.target_node, "priority": task.priority,
        })
        max_attempts = task.max_attempts or self._max_attempts
        last_error = ""
        attempt = 0
        while attempt < max_attempts:
            attempt += 1
            task.attempts = attempt
            outcome = self._run_attempt(task)
            if outcome.get("ok"):
                task.status = "success"
                task.result = outcome.get("result", "")
                task.finished = time.time()
                self.bus.emit("gaia.task.success", {
                    "task_id": task.id, "node": task.target_node,
                    "attempts": attempt,
                })
                result = outcome.get("result", "")
                ret = {"ok": True, "task_id": task.id, "node": task.target_node,
                       "status": "success", "attempts": attempt, "result": result}
                if isinstance(result, dict):
                    ret["tool"] = result      # alias historique (résultat outil)
                elif isinstance(result, str):
                    ret["reply"] = result     # alias historique (réponse Ollama)
                return ret
            last_error = (outcome.get("error")
                          or str(outcome.get("result") or "") or "échec")
            if attempt >= max_attempts:
                break
            backoff = self._backoff(attempt)
            task.status = "pending"   # en attente avant nouvelle tentative
            time.sleep(backoff)
        task.status = "failed"
        task.error = last_error
        task.finished = time.time()
        self.bus.emit("gaia.task.failed", {
            "task_id": task.id, "node": task.target_node,
            "attempts": attempt, "error": last_error[:200],
        })
        return {"ok": False, "task_id": task.id, "node": task.target_node,
                "status": "failed", "attempts": attempt, "error": last_error}

    def _run_attempt(self, task: GaiaTask) -> dict:
        """Une tentative d'exécution avec timeout (thread + join).

        Retourne {ok, result|error, timed_out}.
        """
        timeout = task.timeout if task.timeout is not None else self._default_timeout
        box: dict = {}

        def _go():
            try:
                box["result"] = self._execute_task(task)
            except Exception as e:  # noqa: BLE001 — toute erreur = tentative ratée
                box["error"] = str(e)

        worker = threading.Thread(target=_go, daemon=True)
        worker.start()
        worker.join(timeout=timeout)
        if worker.is_alive():
            return {"ok": False, "timed_out": True,
                    "error": f"timeout après {timeout}s"}
        if "error" in box:
            return {"ok": False, "error": box["error"]}
        res = box["result"]
        if isinstance(res, dict):
            ok = bool(res.get("ok", False))
            if ok:
                return {"ok": True, "result": res}
            return {"ok": False,
                    "error": res.get("error") or str(res.get("result") or res)}
        return {"ok": True, "result": res}

    def _execute_task(self, task: GaiaTask) -> Any:
        """Exécution effective d'une tentative.

        - Hook injectable self._executor (tests / intégrations) s'il est défini
        - Sinon outil local (ToolRegistry) si le goal correspond à un mot-clé
        - Sinon raisonnement Ollama (fallback historique)
        """
        if self._executor is not None:
            return self._executor(task)
        tool_result = self._dispatch_local_tools(task.goal)
        if tool_result is not None:
            return tool_result
        return self.reason(f"[dispatch→{task.target_node}] {task.goal}")

    def _backoff(self, attempt: int) -> float:
        """Backoff exponentiel : base × 2^(attempt-1) → 1s, 2s, 4s."""
        return self._backoff_base * (2 ** (attempt - 1))

    def _dispatch_local_tools(self, goal: str) -> Optional[dict]:
        """Mappe une intention simple vers un outil local."""
        g = goal.lower()
        mapping = [
            (("wifi", "scan wifi", "réseau", "reseau"), "wifi_scan", {}),
            (("bt scan", "bluetooth", "scan bt"), "bt_scan", {}),
            (("agenda", "planning"), "agenda_list", {}),
            (("santé", "sante", "health", "diagnose"), "diagnose", {}),
            (("nodes", "cluster", "nœud", "noeud"), "nodes_healthcheck", {}),
        ]
        for keys, tool_name, kwargs in mapping:
            if any(k in g for k in keys):
                return self.call_tool(tool_name, **kwargs)
        return None

    # ── Routage par type (Volume 5) ─────────────────────────────

    def _detect_task_type(self, goal: str) -> str:
        """Type de tâche déduit du goal (mots-clés, frontières de mot), défaut 'llm'.

        Les frontières de mot (`\b`) évitent les faux positifs : "ia" ne doit
        pas matcher dans "faciale", ni "face" dans "faciale".
        """
        g = goal.lower()
        for keys, ttype in _GOAL_TYPE_KEYWORDS:
            for kw in keys:
                try:
                    if re.search(rf"\b{re.escape(kw)}\b", g):
                        return ttype
                except re.error:  # pragma: no cover — mot-clé exotique
                    if kw in g:
                        return ttype
        return "llm"

    def _node_name_for_role(self, role: str) -> str:
        """Nom du nœud pour un rôle — registre (config), jamais en dur.

        Repli documenté : gaia_common cfg (self_name/peer_name), puis les
        défauts locaux historiques.
        """
        try:
            nodes = get_node_registry()
            for node in nodes.by_role(NodeRole(role)):
                return node.name
        except Exception:
            pass
        try:
            from core.gaia_common import cfg as _gcfg
            if role == "compute":
                return str(_gcfg("self_name", "pc-puissance"))
            return str(_gcfg("peer_name", "mini-pc"))
        except Exception:
            pass
        return "pc-puissance" if role == "compute" else "mini-pc"

    def _route_node(self, task_type: str, preferred_node: str = None) -> str:
        """Route une tâche vers son nœud cible (préférence > type > défaut)."""
        nodes = get_node_registry()
        if preferred_node and nodes.get(preferred_node):
            return preferred_node
        role = GAIA_TYPE_ROUTES.get(task_type, "compute")
        return self._node_name_for_role(role)

    def _best_node_for(self, goal: str) -> str:
        """(rétrocompatible) Meilleur nœud pour un goal selon son type."""
        return self._route_node(self._detect_task_type(goal))

    def task_status(self, task_id: str) -> Optional[dict]:
        task = self._tasks.get(task_id)
        if not task:
            return None
        return {
            "id": task.id,
            "goal": task.goal,
            "node": task.target_node,
            "status": task.status,
            "priority": task.priority,
            "attempts": task.attempts,
            "error": task.error,
            "result": task.result,
        }

    def tasks_list(self) -> list[dict]:
        return [
            {"id": t.id, "goal": t.goal[:60], "node": t.target_node,
             "priority": t.priority, "status": t.status}
            for t in self._tasks.values()
        ]

    # ── Tableau de bord du dispatcher (Volume 5) ────────────────

    def status(self) -> dict:
        """Tableau de bord : file (queue), en-cours (running), échecs (failures).

        Compteurs par statut + détails des tâches (priorité, tentatives).
        """
        with self._lock:
            queue = [self._task_dict(t) for t in self._queue]
            running = [self._task_dict(t) for t in self._tasks.values()
                       if t.status == "running"]
            failures = [self._task_dict(t) for t in self._tasks.values()
                        if t.status == "failed"]
            counts = {
                "pending": sum(1 for t in self._tasks.values()
                               if t.status == "pending"),
                "running": len(running),
                "success": sum(1 for t in self._tasks.values()
                               if t.status == "success"),
                "failed": len(failures),
                "total": len(self._tasks),
            }
        return {
            "queue": queue,
            "running": running,
            "failures": failures,
            "counts": counts,
            "priority_order": list(_PRIORITY_ORDER),
            "retry": {
                "max_attempts": self._max_attempts,
                "backoff_seconds": [self._backoff(i) for i in (1, 2, 3)],
                "default_timeout": self._default_timeout,
            },
        }

    def _task_dict(self, t: GaiaTask) -> dict:
        return {
            "id": t.id,
            "goal": t.goal[:80],
            "node": t.target_node,
            "type": t.task_type,
            "priority": t.priority,
            "status": t.status,
            "attempts": t.attempts,
            "error": t.error,
            "created": round(t.created, 1),
        }

    # ── Status ───────────────────────────────────────────────────

    def health_check(self) -> dict:
        base = super().health_check()
        base.update({
            "model": self._model,
            "ollama_host": f"{self._ollama_host}:{self._ollama_port}",
            "ollama_reachable": self._check_ollama(),
            "thinking": self._thinking,
            "auto_pilot": self._auto_pilot,
            "history_len": len(self._history),
            "tasks": len(self._tasks),
            "queue": len(self._queue),
            "session": self._session_id[:8],
        })
        return base

    # ── Tools ────────────────────────────────────────────────────

    def find_tool(self, query: str = "", category: str = None) -> list[dict]:
        """Cherche des outils dans le ToolRegistry."""
        from .tool import get_tool_registry
        tools = get_tool_registry().find(query, category)
        return [t.to_dict() for t in tools]

    def call_tool(self, name: str, **kwargs) -> dict:
        """Appelle un outil enregistré."""
        from .tool import get_tool_registry
        # Trust gate aussi ici (appel direct agent)
        try:
            from core.trust_mode import gate_tool
            blocked = gate_tool(name, kwargs)
            if blocked is not None:
                return blocked
        except Exception:
            pass
        result = get_tool_registry().call(name, **kwargs)
        # Logger l'appel dans l'historique (sous verrou : _history partagé)
        with self._lock:
            self._history.append(GaiaMessage(
                role="system",
                content=f"[TOOL] {name}(...) -> {'ok' if result.get('ok') else 'error: ' + result.get('error', '?')}"
            ))
            self._history = self._history[-self._history_max:]
        return result

    def tool_status(self) -> dict:
        """Statut du registre d'outils."""
        from .tool import get_tool_registry
        return get_tool_registry().status()

    def status_dict(self) -> dict:
        return {
            "name": self.name,
            "state": self.state.value,
            "model": self._model,
            "ollama": self._ollama_host,
            "connected": self._check_ollama(),
            "thinking": self._thinking,
            "auto_pilot": self._auto_pilot,
            "tasks": self.tasks_list(),
            "dispatcher": self.status(),
        }

    def _log(self, msg: str):
        """Log interne (évite le logging standard)."""
        self.bus.emit("gaia.log", {"message": msg})


# Singleton
_agent: Optional[GaiaAgent] = None


def get_gaia_agent() -> GaiaAgent:
    global _agent
    if _agent is None:
        _agent = GaiaAgent()
    return _agent


def reset_gaia_agent():
    global _agent
    _agent = None
