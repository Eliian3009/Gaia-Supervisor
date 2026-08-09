"""
kernel/__init__.py — Gaia-OS Kernel.
Noyau complet avec cycle de vie, services, bus, IPC.
"""

from .kernel import Kernel, get_kernel
from .boot import boot_os, format_boot_report, ensure_syspath, acquire_boot_lock, release_boot_lock
from .service import (
    KernelService, ServiceRegistry, get_registry, ServiceState, reset_registry,
    ServiceSupervisor, joinable, orphan_threads, warn_orphan_threads,
    register_child, unregister_child, start_supervisor, stop_supervisor, get_supervisor,
    DEFAULT_MAX_RESTARTS, SHUTDOWN_BUDGET, SERVICE_STOP_TIMEOUT,
)
from .eventbus import EventBus, get_bus, reset_bus, make_message, parse_message
from .handoff import (
    Handoff, create_handoff, parse_handoff, send_handoff, check_loop,
    EVENT_HANDOFF_TRANSFER, DEFAULT_MAX_HANDOFFS,
)
from .transport import PeerTransport, LinkState, get_transport, reset_transport
from .config import get as cfg, set_override, reload as reload_config
from .ipc import IPC, get_ipc, reset_ipc
from .scheduler import Scheduler, get_scheduler
from .sysapi import SysAPI, get_sysapi
from .router import Router
from .audit import Gaialyzer
from .node import Node, NodeRole, NodeState, NodeCapabilities, NodeRegistry, get_node_registry
from .gaia import GaiaAgent, GaiaTask, get_gaia_agent
from .group_chat import GroupChat
from .a2a import (
    AgentCard, A2ARegistry, Task, create_task, parse_task,
    submit_task, publish_task, EVENT_TASK, TASK_STATUSES, DEFAULT_TASK_STATUS,
)
from .supervisor_agent import (
    SupervisorAgent, SupervisorRun, SupervisorSubtask,
    get_supervisor_agent, reset_supervisor_agent,
)
from .fault_injection import (
    FaultInjector, InjectedFault,
    run_with_fault_tolerance, safe_run, run_isolated, incident_report,
    FAULT_MUTE, FAULT_CORRUPT, FAULT_TIMEOUT, FAULT_RAISE,
)
from .agent_memory import AgentMemory, create_memory
from .budget import Budget, make_budget
from .eval import evaluate, judge, advocate, loop_until_threshold, DEFAULT_THRESHOLD, DEFAULT_CRITERIA
from .ora_loop import ORALoop, create_ora_loop
from .prompts import (
    PromptContract, register_contract, get_contract,
    record_failure, failure_stats, suggest_improvement, ab_test,
)
from .tool import Tool, ToolRegistry, get_tool_registry

__all__ = [
    "Kernel", "get_kernel",
    "boot_os", "format_boot_report", "ensure_syspath",
    "acquire_boot_lock", "release_boot_lock",
    "KernelService", "ServiceRegistry", "get_registry", "ServiceState",
    "ServiceSupervisor", "joinable", "orphan_threads", "warn_orphan_threads",
    "register_child", "unregister_child", "start_supervisor", "stop_supervisor", "get_supervisor",
    "DEFAULT_MAX_RESTARTS", "SHUTDOWN_BUDGET", "SERVICE_STOP_TIMEOUT",
    "EventBus", "get_bus", "make_message", "parse_message",
    "Handoff", "create_handoff", "parse_handoff", "send_handoff", "check_loop",
    "EVENT_HANDOFF_TRANSFER", "DEFAULT_MAX_HANDOFFS",
    "PeerTransport", "LinkState", "get_transport", "reset_transport",
    "cfg", "set_override", "reload_config",
    "IPC", "get_ipc",
    "Scheduler", "get_scheduler",
    "SysAPI", "get_sysapi",
    "Router", "Gaialyzer",
    "Node", "NodeRole", "NodeState", "NodeCapabilities", "NodeRegistry", "get_node_registry",
    "GaiaAgent", "GaiaTask", "get_gaia_agent",
    "GroupChat",
    "AgentCard", "A2ARegistry", "Task", "create_task", "parse_task",
    "submit_task", "publish_task", "EVENT_TASK", "TASK_STATUSES", "DEFAULT_TASK_STATUS",
    "SupervisorAgent", "SupervisorRun", "SupervisorSubtask",
    "get_supervisor_agent", "reset_supervisor_agent",
    "FaultInjector", "InjectedFault",
    "run_with_fault_tolerance", "safe_run", "run_isolated", "incident_report",
    "FAULT_MUTE", "FAULT_CORRUPT", "FAULT_TIMEOUT", "FAULT_RAISE",
    "AgentMemory", "create_memory",
    "Budget", "make_budget",
    "ORALoop", "create_ora_loop",
    "evaluate", "judge", "advocate", "loop_until_threshold", "DEFAULT_THRESHOLD", "DEFAULT_CRITERIA",
    "PromptContract", "register_contract", "get_contract",
    "record_failure", "failure_stats", "suggest_improvement", "ab_test",
    "Tool", "ToolRegistry", "get_tool_registry",
    "VERSION",
]

# Version du noyau — source unique : fichier VERSION (racine)
try:
    from pathlib import Path
    VERSION = (Path(__file__).resolve().parent.parent / "VERSION").read_text(encoding="utf-8").strip()
except Exception:
    VERSION = "0.0.0-dev"