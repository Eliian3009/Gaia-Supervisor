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

import gaia_common as gc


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
            self.state.iteration = 0
        
        context = self._build_reasoning_context(goal)
        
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
        
        response = gc.ollama_chat(prompt, model=self.llm_model, format="json")
        plan_data = gc.parse_json(response)
        
        plan = Plan(
            actions=[Action(**a) for a in plan_data.get("actions", [])],
            reasoning=plan_data.get("reasoning", ""),
            estimated_cost=plan_data.get("estimated_cost", 0.0)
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
            action.status = ActionStatus.SUCCESS
        except Exception as e:
            action.error = str(e)
            action.status = ActionStatus.FAILED
        
        action.duration_ms = int((time.time() - start) * 1000)
        
        with self._lock:
            self.state.action_history.append(action)
        return action.result
    
    def verify(self, action: Action) -> ActionStatus:
        """Phase 4: VÉRIFIER - Auto-évaluation via Juge/Avocat/Évaluateur (M14)."""
        if action.status == ActionStatus.FAILED:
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
        if initial_observation:
            self.observe(initial_observation, "initial")
        
        while self.state.iteration < self.state.max_iterations:
            self.state.iteration += 1
            
            plan = self.reason(goal)
            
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
                        return {"status": "timeout", "history": self.state.action_history}
            else:
                # Toutes actions réussies
                return {"status": "success", "plan": plan, "history": self.state.action_history}
        
        return {"status": "max_iterations", "history": self.state.action_history}
    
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
        local_tools = {
            "scan_camera": lambda a: __import__("modules.presence").presence.scan_once(**a),
            "recognize_face": lambda a: __import__("modules.face_engine").face_engine.recognize(**a),
            "send_ntfy": lambda a: __import__("modules.alerts").alerts.send(**a),
        }
        if name in local_tools:
            return local_tools[name](args)
        raise ValueError(f"Outil local inconnu: {name}")


# Instance globale pour le thread d'autonomie
_agent_loop_instance = None
_autonomy_thread = None


def start_autonomy_thread(role: str = "head", mcp_url: str = None):
    """Démarre le thread de boucle d'autonomie en arrière-plan."""
    global _agent_loop_instance, _autonomy_thread
    if _autonomy_thread is not None and _autonomy_thread.is_alive():
        return
    
    _agent_loop_instance = GaiaAgentLoop(role=role, mcp_url=mcp_url)
    _autonomy_thread = threading.Thread(target=_autonomy_loop, daemon=True)
    _autonomy_thread.start()
    gc.log_event("auto", f"[M14] Thread autonomie démarré (role={role})", "info")


def _autonomy_loop():
    """Boucle principale d'autonomie : écoute des objectifs et exécute des cycles."""
    # Pour l'instant, attend des objectifs via une file ou API
    # TODO: intégrer avec une queue d'objectifs (ex: depuis API /api/autonomy/goal)
    import time
    while True:
        time.sleep(10)  # Placeholder - remplacé par une queue plus tard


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