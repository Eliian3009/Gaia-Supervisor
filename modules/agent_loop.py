"""
agent_loop.py - Boucle d'autonomie Gaia M14 : Observer → Reason → Act → Verify
Inspiré du pattern "AI Engineering in 76 Minutes" (NotebookLM) + skills gaia-agent-loop, gaia-multi-agent-evaluation.
"""
import threading
import time
import uuid
import json
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum

try:
    import gaia_common as gc
except ImportError:  # pragma: no cover
    from core import gaia_common as gc


class ActionStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    REVISE = "revise"


@dataclass
class Observation:
    type: str
    content: Any
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    confidence: float = 1.0
    source_node: str = "local"


@dataclass
class Action:
    name: str
    args: Dict[str, Any]
    expected_outcome: str
    status: ActionStatus = ActionStatus.PENDING
    result: Any = None
    error: str = ""
    duration_ms: int = 0


@dataclass
class Plan:
    actions: List[Action]
    reasoning: str
    estimated_cost: float = 0.0
    max_iterations: int = 3


@dataclass
class AgentState:
    session_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    observations: List[Observation] = field(default_factory=list)
    current_plan: Optional[Plan] = None
    action_history: List[Action] = field(default_factory=list)
    context_window: List[Dict] = field(default_factory=list)
    iteration: int = 0
    max_iterations: int = 5
    goal: str = ""


class GaiaMCPClient:
    """Client MCP léger pour appeler les outils distants (Puissance:gc.cfg('server_port')/mcp)."""
    
    def __init__(self, server_url: str = None):
        self.server_url = server_url or gc.cfg("mcp_server_url", f"http://10.0.0.1:{gc.cfg('server_port')}/mcp")
    
    def call_tool_sync(self, tool_name: str, args: dict) -> dict:
        """Appel synchrone via HTTP POST (wrapper simple JSON-RPC)."""
        import requests
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": args}
            }
            r = requests.post(self.server_url, json=payload, timeout=30)
            r.raise_for_status()
            return r.json().get("result", {})
        except Exception as e:
            return {"error": str(e)}
    
    def get_resource(self, uri: str) -> str:
        import requests
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "resources/read",
                "params": {"uri": uri}
            }
            r = requests.post(self.server_url, json=payload, timeout=10)
            r.raise_for_status()
            return r.json().get("result", {}).get("contents", [{}])[0].get("text", "")
        except Exception as e:
            return f"Error: {e}"


class GaiaAgentLoop:
    """Moteur principal de la boucle d'autonomie : Observer → Reason → Act → Verify."""
    
    def __init__(self, role: str = "head", mcp_url: str = None):
        self.role = role  # "orchestrator" (Puissance) ou "head" (Mini-PC)
        self.mcp = GaiaMCPClient(mcp_url)
        self.state = AgentState()
        # Modèle selon le rôle : gros sur Puissance, léger sur Mini-PC
        self.llm_model = gc.cfg("chat_model") if role == "orchestrator" else "qwen2.5:3b"
        self._lock = threading.Lock()
    
    def observe(self, raw_input: Any, obs_type: str, **meta) -> Observation:
        """Phase 1: OBSERVER - Capture et structure l'entrée."""
        obs = Observation(
            type=obs_type,
            content=raw_input,
            metadata=meta,
            source_node=self.role
        )
        with self._lock:
            self.state.observations.append(obs)
            self._update_context_window(obs)
        return obs
    
    def reason(self, goal: str) -> Plan:
        """Phase 2: RAISONNER - Génère un plan via LLM + CoT + contexte RAG."""
        with self._lock:
            self.state.goal = goal
            # Do NOT reset iteration here — run_cycle owns the counter.
        
        context = self._build_reasoning_context(goal)
        try:
            from core.nl_intents import intent_catalog_for_llm, match_intent
            context += "\n\n" + intent_catalog_for_llm(35)
            hint = match_intent(goal, min_score=20.0)
            if hint:
                context += f"\nIntent suggéré: tool={hint.spec.tool} args={hint.kwargs} app={hint.spec.app_id}"
        except Exception:
            pass
        
        prompt = f"""Tu es un agent Gaia ({self.role}).
Objectif: {goal}
Contexte: {context}
Historique récent: {[a.name for a in self.state.action_history[-5:]]}

Génère un PLAN JSON STRICT:
{{
  "reasoning": "étape par étape...",
  "actions": [
    {{"name": "outil_mcp", "args": {{...}}, "expected_outcome": "..."}},
    ...
  ],
  "estimated_cost": 0.0
}}"""
        
        messages = [{"role": "user", "content": prompt}]
        response = gc.ollama_chat(messages, model=self.llm_model, format="json")
        plan_data = gc.parse_json(response) if response else {}
        if not isinstance(plan_data, dict):
            plan_data = {}
        raw_actions = plan_data.get("actions") or []
        actions = []
        for a in raw_actions:
            if isinstance(a, dict) and a.get("name"):
                try:
                    actions.append(Action(**{k: v for k, v in a.items() if k in ("name", "args", "expected_outcome", "status", "result", "error", "duration_ms")}))
                except Exception:
                    actions.append(Action(name=str(a.get("name")), args=a.get("args") or {}, expected_outcome=str(a.get("expected_outcome") or "")))
        
        plan = Plan(
            actions=actions,
            reasoning=plan_data.get("reasoning", ""),
            estimated_cost=float(plan_data.get("estimated_cost") or 0.0),
        )
        
        with self._lock:
            self.state.current_plan = plan
        return plan
    
    def act(self, action: Action) -> Any:
        """Phase 3: AGIR - Exécute une action (MCP tool ou local)."""
        action.status = ActionStatus.RUNNING
        start = time.time()
        
        try:
            if action.name.startswith("mcp."):
                tool_name = action.name[4:]
                result = self.mcp.call_tool_sync(tool_name, action.args)
            else:
                result = self._call_local(action.name, action.args)
            
            action.result = result
            if isinstance(result, dict) and result.get("ok") is False:
                action.error = str(result.get("error") or result.get("code") or "tool_failed")
                action.status = ActionStatus.FAILED
            else:
                action.status = ActionStatus.SUCCESS
        except Exception as e:
            action.error = str(e)
            action.status = ActionStatus.FAILED
        
        action.duration_ms = int((time.time() - start) * 1000)
        
        with self._lock:
            self.state.action_history.append(action)
        try:
            from modules import task_canvas as _tc
            if _tc.enabled():
                _tc.record_action(self.state.session_id, self.state.goal, action)
        except Exception:
            pass
        return action.result
    
    def verify(self, action: Action) -> ActionStatus:
        """Phase 4: VÉRIFIER - Auto-évaluation via Juge/Avocat/Évaluateur (M14)."""
        if action.status == ActionStatus.FAILED:
            return ActionStatus.REVISE
        if isinstance(action.result, dict) and action.result.get("ok") is False:
            return ActionStatus.REVISE
        
        # Actions critiques → évaluation complète via auto_eval
        if action.name in ["generate_response", "send_ntfy", "control_hue", "face_recognize", "evaluate_answer"]:
            try:
                from modules.auto_eval import AutoEvaluator
                ev = AutoEvaluator()
                decision = ev.evaluate(
                    question=self.state.goal,
                    answer=str(action.result),
                    context={"action": action.name, "expected": action.expected_outcome}
                )
                if decision.decision == "REJECT":
                    return ActionStatus.REVISE
                elif decision.decision == "REVISE":
                    return ActionStatus.REVISE
            except Exception:
                pass  # Fallback silencieux si auto_eval indisponible
        
        return ActionStatus.SUCCESS
    
    def run_cycle(self, goal: str, initial_observation: Any = None) -> Dict:
        """Exécute un cycle complet O-R-A-V."""
        with self._lock:
            self.state.iteration = 0
            cycle_start = len(self.state.action_history)
        if initial_observation:
            self.observe(initial_observation, "initial")
        
        while self.state.iteration < self.state.max_iterations:
            self.state.iteration += 1
            
            plan = self.reason(goal)

            # Empty / invalid LLM plan is not a silent success.
            if not plan.actions:
                return {
                    "status": "failed",
                    "history": self.state.action_history[cycle_start:],
                    "goal": goal,
                    "error": "empty_plan",
                }
            
            for action in plan.actions:
                self.act(action)
                verify_status = self.verify(action)
                
                if verify_status == ActionStatus.REVISE:
                    self.observe(
                        {"failed_action": action.name, "error": action.error, "result": action.result},
                        "verification_failure"
                    )
                    break
                elif verify_status == ActionStatus.FAILED:
                    if action.duration_ms > 30000:
                        return {
                            "status": "timeout",
                            "history": self.state.action_history[cycle_start:],
                            "goal": goal,
                        }
            else:
                # Toutes actions réussies
                return {
                    "status": "success",
                    "plan": plan,
                    "history": self.state.action_history[cycle_start:],
                    "goal": goal,
                }
        
        return {
            "status": "max_iterations",
            "history": self.state.action_history[cycle_start:],
            "goal": goal,
        }
    
    def _update_context_window(self, obs: Observation):
        self.state.context_window.append({
            "role": "observation",
            "content": str(obs.content)[:2000],
            "timestamp": obs.timestamp
        })
        if len(self.state.context_window) > 20:
            self.state.context_window = self.state.context_window[-20:]
    
    def _build_reasoning_context(self, goal: str) -> str:
        parts = [f"Objectif: {goal}"]
        if self.state.context_window:
            parts.append("Contexte récent:")
            for ctx in self.state.context_window[-10:]:
                parts.append(f"  [{ctx['role']}] {ctx['content'][:500]}")
        try:
            from modules import task_canvas as _tc
            if _tc.enabled():
                cv = _tc.compress_for_context(self.state.session_id)
                if cv.get("ok") and cv.get("mermaid"):
                    parts.append("Task canvas (Mermaid):")
                    parts.append(cv["mermaid"][:3000])
        except Exception:
            pass
        try:
            from core.memory_store import search
            rag_results = search(goal, k=3)
            if rag_results:
                parts.append("RAG pertinent:")
                for r in rag_results:
                    parts.append(f"  - {r['text'][:300]} (score: {r['score']:.2f})")
        except Exception:
            pass
        return "\n".join(parts)
    
    def _call_local(self, name: str, args: dict) -> Any:
        args = args or {}
        bridges = {
            "ruview_presence": ("modules.ruview_bridge", "presence"),
            "ruview_claim_check": ("modules.ruview_bridge", "claim_check"),
            "openship_status": ("modules.openship_deploy", "openship_status"),
            "openship_list": ("modules.openship_deploy", "openship_list"),
            "openship_deploy": ("modules.openship_deploy", "openship_deploy"),
            "crg_impact": ("modules.code_review_graph_bridge", "get_impact_radius"),
            "crg_build": ("modules.code_review_graph_bridge", "build_or_update"),
            "worldmonitor_brief": ("modules.worldmonitor_feed", "brief"),
            "orca_spawn": ("modules.orca_orchestrator", "spawn_fleet"),
            "omniroute": ("modules.omniroute_local", "route"),
            "integrations_status": ("core.integrations_registry", "status"),
            "unreal_status": ("modules.unreal_bridge", "unreal_status"),
            "unreal_generate_cpp": ("modules.unreal_bridge", "unreal_generate_cpp"),
            "hermes_review_unreal": ("modules.unreal_bridge", "hermes_review_unreal"),
            "hermes_unreal_workflow": ("modules.unreal_bridge", "hermes_unreal_workflow"),
            "unreal_build": ("modules.unreal_bridge", "unreal_build"),
        }
        if name in bridges:
            mod_name, fn_name = bridges[name]
            mod = __import__(mod_name, fromlist=[fn_name])
            fn = getattr(mod, fn_name)
            try:
                return fn(**args) if args else fn()
            except TypeError as e:
                # Never retry mutative/known bridges with empty defaults.
                return {"ok": False, "error": f"bad_args: {e}", "code": "bad_args", "tool": name}
        return self._tool_registry_call(name, args)

    def _tool_registry_call(self, name: str, args: dict) -> Any:
        try:
            from kernel.tool import get_tool_registry
            reg = get_tool_registry()
            return reg.call(name, **(args or {}))
        except Exception as e:
            return {"ok": False, "error": str(e)[:160], "code": "tool_registry_error", "tool": name}

    def status(self) -> dict:
        """État de la boucle pour IPC boot."""
        try:
            from core import autopilot as ap
            ap_status = ap.status()
        except Exception:
            ap_status = {"ok": False}
        return {
            "ok": True,
            "role": self.role,
            "goal": self.state.goal,
            "iteration": self.state.iteration,
            "history_len": len(self.state.action_history),
            "autopilot": ap_status,
        }

    def process(self, payload: dict | None = None) -> dict:
        """IPC: enqueue or run one goal immediately."""
        payload = payload or {}
        goal = (payload.get("goal") or "").strip()
        if goal:
            try:
                from core import autopilot as ap
                return ap.enqueue_goal(goal, priority=int(payload.get("priority", 5)))
            except Exception as e:
                return {"ok": False, "error": str(e)}
        return self.tick()

    def tick(self) -> dict:
        """Un cycle Autopilot: pop goal + run_cycle si enabled."""
        try:
            from core import autopilot as ap
        except Exception as e:
            return {"ok": False, "error": f"autopilot import: {e}"}

        if not ap.is_enabled():
            return {"ok": True, "skipped": True, "reason": "autopilot_off"}

        popped = ap.pop_goal()
        if not popped.get("ok"):
            return {"ok": True, "skipped": True, "reason": "empty_queue"}

        item = popped["goal"]
        token = ap.enter_agent_loop_context()
        try:
            # Intent NL direct (score élevé) — évite plan LLM vide
            try:
                from core.nl_intents import resolve_goal
                direct = resolve_goal(item["goal"])
                if direct and direct.get("ok") and not direct.get("enqueue"):
                    ap.complete_goal(item["id"], result=direct, ok=True)
                    ap.audit("cycle_intent", {"goal_id": item["id"], "goal": item["goal"]}, direct)
                    return {"ok": True, "goal": item, "result": direct, "via": "nl_intent"}
            except Exception:
                pass

            # Cycle réel — échec si plan LLM vide ou Ollama indisponible
            hist_before = len(self.state.action_history)
            result = self._run_cycle_resilient(item["goal"])
            hist = result.get("history") or self.state.action_history[hist_before:]
            slim = {
                "status": result.get("status"),
                "error": result.get("error"),
                "goal": result.get("goal") or item["goal"],
                "actions": [
                    {"name": getattr(a, "name", a), "status": getattr(getattr(a, "status", None), "value", str(getattr(a, "status", "")))}
                    for a in hist
                ][:20],
            }
            ap.complete_goal(item["id"], result=slim, ok=slim.get("status") == "success")
            ap.audit("cycle", {"goal_id": item["id"], "goal": item["goal"]}, slim)
            return {"ok": True, "goal": item, "result": slim}
        finally:
            ap.reset_caller_context(token)

    def _sim_cycle(self, goal: str, error: str | None = None) -> dict:
        """Déprécié — plus de succès SIM factice. Conservé pour compat imports."""
        out = {
            "status": "failed",
            "history": [],
            "goal": goal,
            "error": error or "sim_disabled",
        }
        return out

    def _run_cycle_resilient(self, goal: str) -> dict:
        try:
            return self.run_cycle(goal)
        except Exception as e:
            return {
                "status": "failed",
                "history": [],
                "goal": goal,
                "error": str(e)[:160],
            }

    def stop(self) -> None:
        """No-op stop for boot service."""
        return None


# Instance globale pour le thread d'autonomie
_agent_loop_instance = None
_autonomy_thread = None
_autonomy_stop = threading.Event()
_autonomy_lock = threading.RLock()


def start_autonomy_thread(role: str = "head", mcp_url: str = None):
    """Démarre le thread de boucle d'autonomie en arrière-plan."""
    global _agent_loop_instance, _autonomy_thread
    with _autonomy_lock:
        if _autonomy_thread is not None and _autonomy_thread.is_alive():
            return {"ok": True, "started": False, "reason": "already_running"}

        _autonomy_stop.clear()
        _agent_loop_instance = GaiaAgentLoop(role=role, mcp_url=mcp_url)
        _autonomy_thread = threading.Thread(target=_autonomy_loop, daemon=True, name="gaia-autonomy")
        _autonomy_thread.start()
        try:
            gc.log_event("auto", f"[M14] Thread autonomie démarré (role={role})", "info")
        except Exception:
            pass
        return {"ok": True, "started": True, "role": role}


def stop_autonomy_thread(join_timeout: float = 2.0):
    """Arrête le thread d'autonomie."""
    global _autonomy_thread
    with _autonomy_lock:
        _autonomy_stop.set()
        thr = _autonomy_thread
    if thr is not None and thr.is_alive():
        thr.join(timeout=join_timeout)
    with _autonomy_lock:
        if _autonomy_thread is thr and (thr is None or not thr.is_alive()):
            _autonomy_thread = None
    return {"ok": True}


def _autonomy_loop():
    """Boucle principale : consomme la queue Autopilot périodiquement."""
    global _autonomy_thread
    try:
        while not _autonomy_stop.is_set():
            try:
                from core import autopilot as ap
                interval = float(ap.status().get("interval_sec", 15) or 15)
                if ap.is_enabled():
                    loop = get_agent_loop()
                    if loop:
                        loop.tick()
            except Exception:
                interval = 15.0
            _autonomy_stop.wait(timeout=max(5.0, interval))
    finally:
        with _autonomy_lock:
            if threading.current_thread() is _autonomy_thread:
                _autonomy_thread = None


def get_agent_loop(role: str = "head", mcp_url: str = None) -> Optional[GaiaAgentLoop]:
    """Retourne l'instance active de la boucle d'agent, ou en crée une nouvelle si nécessaire."""
    global _agent_loop_instance
    if _agent_loop_instance is None:
        _agent_loop_instance = GaiaAgentLoop(role=role, mcp_url=mcp_url)
    return _agent_loop_instance


if __name__ == "__main__":
    # Test ad-hoc: PYTHONPATH= D:\Gaia\.venv\Scripts\python.exe -c "
    # from modules.agent_loop import GaiaAgentLoop
    # agent = GaiaAgentLoop(role='head', mcp_url='http://10.0.0.1gc.cfg("server_port")/mcp')
    # result = agent.run_cycle('Surveille la pièce et alerte si visage inconnu', initial_observation={'type': 'camera_start'})
    # gc.log_event("auto", result['status'], len(result['history'], "info"))
    # "
    gc.log_event("auto", "agent_loop.py - Import OK. Test via ligne de commande ci-dessus.", "info")