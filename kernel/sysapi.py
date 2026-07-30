"""
kernel/sysapi.py — API REST du noyau Gaia-OS.
Expose les services kernel via des handlers compatibles FastAPI.
"""

from .kernel import get_kernel
from .service import get_registry
from .ipc import get_ipc


class SysAPI:
    """Interface programmable du noyau.
    
    Peut être montée sous FastAPI :
        from kernel.sysapi import sysapi
        app.include_router(sysapi.router)
    """

    def __init__(self):
        self.kernel = get_kernel()

    # ── Status ──────────────────────────────────────────────────

    def status(self) -> dict:
        return {
            "kernel": self.kernel.status(),
            "services": {
                "running": [s.health_check() for s in self.kernel.registry.running()],
                "failed": [s.health_check() for s in self.kernel.registry.failed()],
            },
            "apis": get_ipc().list_apis(),
        }

    def services_list(self) -> list[dict]:
        return [
            {
                "name": name,
                "state": svc.state.value,
                "uptime": round(svc.uptime, 1),
                "depends": svc.depends,
            }
            for name, svc in self.kernel.registry.all().items()
        ]

    def service_detail(self, name: str) -> dict:
        svc = self.kernel.registry.get(name)
        if not svc:
            return {"error": f"Service '{name}' non trouvé"}
        hc = svc.health_check()
        hc["depends"] = svc.depends
        return hc

    # ── Commands ────────────────────────────────────────────────

    def service_start(self, name: str) -> dict:
        svc = self.kernel.registry.get(name)
        if not svc:
            return {"ok": False, "error": f"Service '{name}' inconnu"}
        try:
            svc.start()
            return {"ok": True, "state": svc.state.value}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def service_stop(self, name: str) -> dict:
        svc = self.kernel.registry.get(name)
        if not svc:
            return {"ok": False, "error": f"Service '{name}' inconnu"}
        svc.stop()
        return {"ok": True, "state": svc.state.value}

    def service_restart(self, name: str) -> dict:
        svc = self.kernel.registry.get(name)
        if not svc:
            return {"ok": False, "error": f"Service '{name}' inconnu"}
        try:
            svc.restart()
            return {"ok": True, "state": svc.state.value}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # ── Audit ────────────────────────────────────────────────────

    def run_audit(self, section: str = None) -> dict:
        from .audit import Gaialyzer
        g = Gaialyzer()
        clean = g.run(section=section)
        return {
            "ok": clean,
            "failures": g.failures,
            "warnings": g.warnings,
        }

    # ── Events ────────────────────────────────────────────────────

    def events(self, event_filter: str = None, limit: int = 20) -> list[dict]:
        return self.kernel.bus.history(event_filter=event_filter, limit=limit)

    # ── Router ────────────────────────────────────────────────────

    def router_dispatch(self, intent: str) -> dict:
        from .router import Router
        r = Router()
        return r.dispatch(intent)

    def router_routes(self) -> list[dict]:
        from .router import Router
        r = Router()
        return r.list_routes()

    # ── Ga-ia ────────────────────────────────────────────────────

    def gaia_reason(self, user_input: str) -> dict:
        from .gaia import get_gaia_agent
        agent = get_gaia_agent()
        if not agent.is_running:
            agent.init()
            agent.start()
        response = agent.reason(user_input)
        return {"response": response}

    def gaia_status(self) -> dict:
        from .gaia import get_gaia_agent
        return get_gaia_agent().status_dict()

    def gaia_dispatch(self, goal: str, node: str = None) -> dict:
        from .gaia import get_gaia_agent
        return get_gaia_agent().dispatch_task(goal, preferred_node=node)

    def gaia_tasks(self) -> list[dict]:
        from .gaia import get_gaia_agent
        return get_gaia_agent().tasks_list()

    def gaia_autopilot(self, start: bool = True, interval: float = 60.0) -> dict:
        from .gaia import get_gaia_agent
        agent = get_gaia_agent()
        if start:
            agent.start_auto_pilot(interval)
            return {"ok": True, "auto_pilot": True, "interval": interval}
        else:
            agent.stop_auto_pilot()
            return {"ok": True, "auto_pilot": False}

    # ── Nodes ────────────────────────────────────────────────────

    def nodes_status(self) -> dict:
        from .node import get_node_registry
        return get_node_registry().status()

    def nodes_healthcheck(self) -> dict:
        from .node import get_node_registry
        return get_node_registry().healthcheck()

    # ── Tools ────────────────────────────────────────────────────

    def tools_search(self, query: str = "", category: str = None) -> list[dict]:
        from .gaia import get_gaia_agent
        return get_gaia_agent().find_tool(query, category)

    def tools_call(self, name: str, **kwargs) -> dict:
        from .gaia import get_gaia_agent
        return get_gaia_agent().call_tool(name, **kwargs)

    def tools_status(self) -> dict:
        from .gaia import get_gaia_agent
        return get_gaia_agent().tool_status()


# Singleton
_sysapi: SysAPI | None = None


def get_sysapi() -> SysAPI:
    global _sysapi
    if _sysapi is None:
        _sysapi = SysAPI()
    return _sysapi
