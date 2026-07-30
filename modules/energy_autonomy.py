"""
energy_autonomy.py - Autonomie Énergétique & Tokens M20 (Gaia-Supervisor)
Budget tokens/cycle, fenêtre glissante, summarisation, cycles veille/réveil, tracking énergie
"""
import sys
import time
import threading
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any, Tuple
from collections import deque

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc


@dataclass
class TokenBudget:
    """Budget tokens par cycle/agent."""
    max_tokens_per_cycle: int = 8000
    reserve_tokens: int = 2000
    estimated_cost_per_action: Dict[str, int] = field(default_factory=lambda: {
        "llm_call": 500,
        "rag_search": 200,
        "vision_analyze": 1000,
        "auto_eval": 800,
        "mcp_tool": 300
    })


@dataclass
class EnergyProfile:
    """Profil consommation énergétique par composant (Watts)."""
    gpu_idle: float = 15.0
    gpu_inference: float = 180.0      # 4070 Ti sous charge
    gpu_vision: float = 220.0         # gemma4:12b + YOLO
    cpu_idle: float = 35.0
    cpu_load: float = 65.0
    ram_per_gb: float = 0.3
    storage_per_tb: float = 5.0
    network_per_mbps: float = 0.1


@dataclass
class CircadianConfig:
    """Cycle veille/réveil configurable."""
    sleep_start: str = "02:00"        # HH:MM
    sleep_end: str = "06:00"          # HH:MM
    sleep_fps: float = 0.1            # Capture réduite en veille
    awake_fps: float = 1.0            # Normal
    min_battery_pct: float = 20.0     # Si laptop


class ContextWindowManager:
    """Fenêtre glissante de contexte avec summarisation automatique."""
    
    def __init__(self, max_items: int = 20, max_tokens: int = 8000):
        self.max_items = max_items
        self.max_tokens = max_tokens
        self.items: deque = deque(maxlen=max_items)
        self.summarized_count = 0
    
    def add(self, item: Dict[str, Any], priority: str = "normal") -> bool:
        """Ajoute un item, déclenche summarisation si nécessaire."""
        tokens = item.get("tokens", self._estimate_tokens(str(item)))
        item["tokens"] = tokens
        item["priority"] = priority  # "critical", "high", "normal"
        item["ts"] = time.time()
        
        current_tokens = sum(i["tokens"] for i in self.items)
        if current_tokens + tokens > self.max_tokens:
            if not self._compress():
                return False  # Impossible de faire de la place
        
        self.items.append(item)
        return True
    
    def _estimate_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)  # Approximation ~4 chars/token
    
    def _compress(self) -> bool:
        """Summarise les plus anciens items 'normal' via LLM léger."""
        # Trouve les items à summariser (priority normal, plus anciens)
        normal_items = [i for i in self.items if i["priority"] == "normal"]
        if len(normal_items) < 5:
            return False  # Pas assez pour gagner de la place
        
        to_summarize = normal_items[:5]  # Les 5 plus anciens
        text = "\n".join([str(i.get("content", i)) for i in to_summarize])
        
        # Summarisation via qwen2.5:3b
        try:
            import gaia_common as gc
            prompt = f"Résume en 3 phrases max, garde les faits clés:\n{text}"
            summary = gc.ollama_chat([{"role": "user", "content": prompt}], 
                                      model="qwen2.5:3b", temperature=0.1, num_predict=200)
            
            # Remplace les 5 items par 1 résumé
            for _ in range(5):
                self.items.popleft()
            self.items.appendleft({
                "role": "summary",
                "content": summary,
                "tokens": len(summary) // 4,
                "priority": "high",
                "ts": time.time(),
                "summarized_from": 5
            })
            self.summarized_count += 1
            return True
        except Exception:
            return False
    
    def get_context(self, max_tokens: int = None) -> str:
        """Retourne le contexte concaténé dans la limite de tokens."""
        limit = max_tokens or self.max_tokens
        total = 0
        parts = []
        for item in reversed(self.items):
            t = item.get("tokens", 0)
            if total + t > limit:
                break
            parts.append(str(item.get("content", item)))
            total += t
        return "\n".join(reversed(parts))
    
    def get_stats(self) -> Dict:
        return {
            "items": len(self.items),
            "total_tokens": sum(i["tokens"] for i in self.items),
            "max_tokens": self.max_tokens,
            "summarized_count": self.summarized_count,
            "priorities": {
                "critical": sum(1 for i in self.items if i["priority"] == "critical"),
                "high": sum(1 for i in self.items if i["priority"] == "high"),
                "normal": sum(1 for i in self.items if i["priority"] == "normal")
            }
        }


class EnergyAutonomyManager:
    """Gestionnaire autonomie énergétique + tokens (M20)."""
    
    def __init__(self):
        self.token_budget = TokenBudget(
            max_tokens_per_cycle=gc.cfg("max_tokens_per_cycle", 10000),
            reserve_tokens=gc.cfg("reserve_tokens", 2000)
        )
        self.energy_profile = EnergyProfile()
        self.circadian = CircadianConfig(
            sleep_start=gc.cfg("circadian_sleep_start", "02:00"),
            sleep_end=gc.cfg("circadian_sleep_end", "06:00"),
            sleep_fps=gc.cfg("circadian_sleep_fps", 0.1),
            awake_fps=gc.cfg("circadian_awake_fps", 1.0)
        )
        self.context_manager = ContextWindowManager(
            max_items=gc.cfg("context_max_items", 20),
            max_tokens=gc.cfg("context_max_tokens", 8000)
        )
        
        self._lock = threading.Lock()
        self._daily_energy_joules = 0.0
        self._cycle_count = 0
        self._sleep_mode = False
    
    def check_token_budget(self, estimated_cost: float) -> Tuple[bool, str]:
        """Vérifie si l'action rentre dans le budget."""
        current = sum(self.context_manager.items[i]["tokens"] for i in range(len(self.context_manager.items)))
        available = self.token_budget.max_tokens_per_cycle - self.token_budget.reserve_tokens
        if current + estimated_cost > available:
            return False, f"Budget tokens dépassé: {current + estimated_cost:.0f}/{available}"
        return True, "OK"
    
    def estimate_action_cost(self, action: str) -> int:
        """Estime le coût en tokens d'une action."""
        return self.token_budget.estimated_cost_per_action.get(action, 500)
    
    def record_action(self, action: str, actual_tokens: int = None, duration_ms: int = 0, success: bool = True):
        """Enregistre une action pour tracking."""
        cost = actual_tokens or self.estimate_action_cost(action)
        self.context_manager.add({
            "role": "action",
            "content": f"{action}: {actual_tokens or 'est'} tokens",
            "action": action,
            "duration_ms": duration_ms,
            "success": success
        }, priority="high" if not success else "normal")
        
        # Énergie
        watts = self._estimate_watts(action, duration_ms)
        joules = (duration_ms / 1000.0) * watts
        with self._lock:
            self._daily_energy_joules += joules
            self._cycle_count += 1
    
    def _estimate_watts(self, action: str, duration_ms: int) -> float:
        """Estime la puissance selon l'action."""
        if "vision" in action or "yolo" in action:
            return self.energy_profile.gpu_vision
        elif "llm" in action or "generate" in action:
            return self.energy_profile.gpu_inference
        elif "rag" in action or "search" in action:
            return self.energy_profile.cpu_load
        return self.energy_profile.cpu_idle
    
    def get_energy_report(self) -> Dict:
        """Rapport énergétique journalier."""
        with self._lock:
            kwh = self._daily_energy_joules / 3_600_000
            return {
                "daily_kwh": round(kwh, 4),
                "daily_joules": round(self._daily_energy_joules, 1),
                "cycles": self._cycle_count,
                "avg_watts": round(self._daily_energy_joules / max(1, self._cycle_count * 0.001), 1) if self._cycle_count else 0,
                "target_kwh": 5.0,
                "within_target": kwh < 5.0
            }
    
    def check_circadian(self) -> bool:
        """Vérifie si on doit être en mode veille."""
        now = time.localtime()
        current_min = now.tm_hour * 60 + now.tm_min
        sleep_start = self._parse_time(self.circadian.sleep_start)
        sleep_end = self._parse_time(self.circadian.sleep_end)
        
        if sleep_start <= sleep_end:
            in_sleep = sleep_start <= current_min < sleep_end
        else:  # Traverse minuit
            in_sleep = current_min >= sleep_start or current_min < sleep_end
        
        if in_sleep != self._sleep_mode:
            self._sleep_mode = in_sleep
            gc.log_event("energy", f"Circadian mode: {'SLEEP' if in_sleep else 'AWAKE'}", "info")
        return self._sleep_mode
    
    def _parse_time(self, hm: str) -> int:
        h, m = map(int, hm.split(":"))
        return h * 60 + m
    
    def get_fps_target(self) -> float:
        """FPS cible selon mode veille/réveil."""
        return self.circadian.sleep_fps if self._sleep_mode else self.circadian.awake_fps
    
    def get_context(self, max_tokens: int = None) -> str:
        return self.context_manager.get_context(max_tokens)
    
    def add_to_context(self, item: Dict, priority: str = "normal") -> bool:
        return self.context_manager.add(item, priority)
    
    def get_status(self) -> Dict:
        return {
            "token_budget": {
                "max_per_cycle": self.token_budget.max_tokens_per_cycle,
                "reserve": self.token_budget.reserve_tokens,
                "context_tokens": sum(i["tokens"] for i in self.context_manager.items)
            },
            "energy": self.get_energy_report(),
            "circadian": {
                "sleep_mode": self._sleep_mode,
                "sleep_start": self.circadian.sleep_start,
                "sleep_end": self.circadian.sleep_end,
                "target_fps": self.get_fps_target()
            },
            "context_window": self.context_manager.get_stats()
        }


# Singleton
_energy_mgr = None
_energy_lock = threading.Lock()


def get_energy_manager() -> EnergyAutonomyManager:
    global _energy_mgr
    with _energy_lock:
        if _energy_mgr is None:
            _energy_mgr = EnergyAutonomyManager()
        return _energy_mgr


# Helpers
def check_token_budget(cost: int) -> Tuple[bool, str]:
    return get_energy_manager().check_token_budget(cost)


def record_action(action: str, tokens: int = None, duration_ms: int = 0, success: bool = True):
    get_energy_manager().record_action(action, tokens, duration_ms, success)


def get_energy_status() -> Dict:
    return get_energy_manager().get_status()


def get_circadian_fps() -> float:
    return get_energy_manager().get_fps_target()


# Endpoints FastAPI
def get_energy_endpoints(app):
    @app.get("/api/energy/status")
    def api_energy_status():
        return get_energy_status()
    
    @app.get("/api/energy/report")
    def api_energy_report():
        return get_energy_manager().get_energy_report()
    
    @app.post("/api/energy/circadian")
    def api_energy_circadian(payload: dict):
        mgr = get_energy_manager()
        if "sleep_start" in payload:
            mgr.circadian.sleep_start = payload["sleep_start"]
        if "sleep_end" in payload:
            mgr.circadian.sleep_end = payload["sleep_end"]
        if "sleep_fps" in payload:
            mgr.circadian.sleep_fps = float(payload["sleep_fps"])
        if "awake_fps" in payload:
            mgr.circadian.awake_fps = float(payload["awake_fps"])
        return {"ok": True, "config": asdict(mgr.circadian)}
    
    @app.get("/api/energy/context")
    def api_energy_context(max_tokens: int = None):
        return {"context": get_energy_manager().get_context(max_tokens), "stats": get_energy_manager().context_manager.get_stats()}


# Test ad-hoc
if __name__ == "__main__":
    mgr = EnergyAutonomyManager()
    gc.log_event("auto", "EnergyAutonomyManager init OK", "info")
    gc.log_event("auto", f"Token budget: {mgr.token_budget.max_tokens_per_cycle} (reserve: {mgr.token_budget.reserve_tokens})", "info")
    gc.log_event("auto", f"Circadian: {mgr.circadian.sleep_start}-{mgr.circadian.sleep_end}", "info")
    gc.log_event("auto", f"Context window: {mgr.context_manager.max_items} items, {mgr.context_manager.max_tokens} tokens", "info")
    
    # Test
    ok, msg = mgr.check_token_budget(500)
    gc.log_event("auto", f"Budget check: {ok} - {msg}", "info")
    mgr.record_action("test_action", tokens=100, duration_ms=500)
    gc.log_event("auto", f"Status: {mgr.get_status()}", "info")
