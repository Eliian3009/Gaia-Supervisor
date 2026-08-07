"""
kernel/gaia.py — Ga-ia : Agent IA du noyau Gaia-OS.
Tire parti de l'infrastructure : Ollama sur PC Puissance, dispatch sur Mini-PC.
"""

import time
import json
import uuid
import threading
from typing import Optional
from dataclasses import dataclass, field

from .service import KernelService, ServiceState
from .node import get_node_registry, NodeRole
from .eventbus import get_bus
from .config import get as cfg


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
            self._model = "huihui_ai/huihui-4:8b"
            self._ollama_host = "127.0.0.1"
            self._ollama_port = 11434
        self._history: list[GaiaMessage] = []
        self._tasks: dict[str, GaiaTask] = {}
        self._session_id: str = uuid.uuid4().hex[:12]
        self._thinking: bool = False
        self._auto_pilot: bool = False
        self._auto_thread: Optional[threading.Thread] = None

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
        power_ip = next((n["ip"] for n in nodes_list if n.get("role") == "compute"), cfg("self_ip", "10.0.0.1"))
        head_ip = next((n["ip"] for n in nodes_list if n.get("role") == "head"), cfg("peer_ip", "10.0.0.2"))

        prompt = f"""Tu es Ga-ia, l'intelligence artificielle du système Gaia-OS.

Tu orchestres un cluster RJ45 (2 nœuds, pas de VM) :

1. PC Puissance ({power_ip}) — GPU RTX 4070 Ti 12 Go
   → Héberge Ollama (nemotron-nano:9b, qwen2.5, gemma)
   → Compute lourd, inference IA

2. Mini-PC ({head_ip}) — Ryzen 9 8845HS, Radeon 780M
   → Capture caméra, reconnaissance faciale, présence
   → Lien direct RJ45 uniquement (gateway {power_ip})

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

        # Ajouter le message utilisateur
        self._history.append(GaiaMessage(role="user", content=user_input))

        # Ajouter le contexte système si fourni
        enriched = self._system_prompt
        if context:
            enriched += f"\n\nContexte actuel :\n{json.dumps(context, indent=2, ensure_ascii=False)[:1500]}"

        # Appeler Ollama
        try:
            msgs = [{"role": m.role, "content": m.content} for m in self._history[-10:]]
            response = self._ollama_chat(msgs)
        except Exception as e:
            response = f"[Erreur Ollama : {e}]"

        if response:
            # Ajouter la réponse à l'historique
            self._history.append(GaiaMessage(role="assistant", content=response))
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
                        # Enqueue recovery goal once
                        try:
                            ap.enqueue_goal(f"Diagnostiquer service {svc.name}", priority=8)
                        except Exception:
                            pass
            except Exception:
                pass
            time.sleep(interval)

    # ── Dispatch de tâches ──────────────────────────────────────

    def dispatch_task(self, goal: str, preferred_node: str = None) -> dict:
        """Dispatche une tâche vers le meilleur nœud.
        
        - Si un nœud est préféré, l'utilise
        - Sinon, détermine le meilleur nœud selon les capacités
        """
        nodes = get_node_registry()

        # Déterminer la cible
        target = preferred_node
        if not target or not nodes.get(target):
            target = self._best_node_for(goal)

        task = GaiaTask(goal=goal, target_node=target)
        self._tasks[task.id] = task
        task.status = "running"

        # Émettre l'ordre sur le bus
        self.bus.emit("gaia.task.dispatched", {
            "task_id": task.id,
            "goal": goal,
            "node": target,
        })

        # Exécution locale via ToolRegistry (mots-clés → outil).
        tool_result = self._dispatch_local_tools(goal)
        if tool_result is not None:
            task.status = "success" if tool_result.get("ok") else "error"
            task.result = tool_result
            return {
                "ok": bool(tool_result.get("ok")),
                "task_id": task.id,
                "node": target,
                "status": task.status,
                "tool": tool_result,
            }

        # Fallback : raisonnement Ollama sur le nœud cible (souvent pc-puissance).
        try:
            reply = self.reason(f"[dispatch→{target}] {goal}")
            task.status = "success"
            task.result = reply
            return {"ok": True, "task_id": task.id, "node": target, "status": "success", "reply": reply}
        except Exception as e:
            task.status = "error"
            task.result = str(e)
            return {"ok": False, "task_id": task.id, "node": target, "status": "error", "error": str(e)}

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

    def _best_node_for(self, goal: str) -> str:
        """Détermine le meilleur nœud pour une tâche selon son type."""
        goal_lower = goal.lower()

        # Tâches IA → PC Puissance
        if any(kw in goal_lower for kw in ["ia", "llm", "inference", "ollama",
                                             "gemma", "raisonnement", "compute"]):
            return "pc-puissance"

        # Tâches capture → Mini-PC
        if any(kw in goal_lower for kw in ["camera", "capture", "presence",
                                             "face", "visage", "video"]):
            return "mini-pc"

        # Orchestration / outils locaux → PC Puissance (hôte Opal)
        return "pc-puissance"

    def task_status(self, task_id: str) -> Optional[dict]:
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
        return [
            {"id": t.id, "goal": t.goal[:60], "node": t.target_node, "status": t.status}
            for t in self._tasks.values()
        ]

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
        result = get_tool_registry().call(name, **kwargs)
        # Logger l'appel dans l'historique
        self._history.append(GaiaMessage(
            role="system",
            content=f"[TOOL] {name}(...) -> {'ok' if result.get('ok') else 'error: ' + result.get('error', '?')}"
        ))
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
