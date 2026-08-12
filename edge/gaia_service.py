#!/usr/bin/env python3
"""
edge/gaia_service.py — Wrapper Service Windows pour Gaia-Opal V1110.

Transforme NodeAgent + EdgeLLM en service Windows (background 24/7) :
  - Capture USB + RTSP (UVC)
  - Presence/face (mediapipe)
  - LLM local Q4_K_M inference
  - Mesh RF45 (10.0.0.2 ↔ 10.0.0.1)

Trust=0 — aucun secret. Service local-system (pas admin).

Usage (install — PS5.1 admin requis une fois) :
    pip install pywin32
    python edge/gaia_service.py install
    python edge/gaia_service.py start

Usage (run direct / debug) :
    python edge/gaia_service.py debug
"""
from __future__ import annotations

import os
import sys
import time
import socket
import logging
import threading
from typing import Any, Optional

log = logging.getLogger("gaia.edge.gaia_service")

# ── Config (gc.cfg → Trust=0) ──
SERVICE_NAME = "Gaia-Opal-Edge"
SERVICE_DISPLAY = "Gaia-Opal Edge Node (Mini-PC)"
SERVICE_DESC = "Capture USB + Presence + LLM Edge Q4_K_M — Mesh RF45 (v1000+)"
MESH_NODE_IP = os.environ.get("GAIA_MESH_NODE_IP", "10.0.0.2")  # Mini-PC tête
PC_PUISSANCE_IP = os.environ.get("GAIA_PC_CPU", "10.0.0.1")

# ── Service Windows (pywin32) ──
try:
    import win32serviceutil
    import win32service
    import win32event
    import servicemanager
    HAS_PYWIN32 = True
except ImportError:
    HAS_PYWIN32 = False


class GaiaEdgeService(win32serviceutil.ServiceFramework if HAS_PYWIN32 else object):
    """Service Windows — NodeAgent + EdgeLLM en arrière-plan (24/7)."""

    _svc_name_ = SERVICE_NAME
    _svc_display_name_ = SERVICE_DISPLAY
    _svc_description_ = SERVICE_DESC

    def __init__(self, args: Optional[list] = None) -> None:
        if HAS_PYWIN32:
            super().__init__(args or [SERVICE_NAME])
            self._stop_event = win32event.CreateEvent(None, 0, 0, None)
        self._running = False
        self._agent: Optional[Any] = None
        self._llm: Optional[Any] = None
        self._orch: Optional[Any] = None   # V1520 Orchestrateur EventBus
        self._threads: list[threading.Thread] = []

    def _start_components(self) -> None:
        """Démarre NodeAgent + EdgeLLM (capture, presence, LLM, mesh)."""
        from edge.node_agent import NodeAgent
        from edge.edge_llm import EdgeLLM
        self._agent = NodeAgent()
        self._llm = EdgeLLM()
        self._agent.start()
        self._llm.start()
        log.info("GaiaEdgeService — NodeAgent + EdgeLLM démarrés")

        # V1520 — Orchestrateur Frigate → LLM Edge → Action
        try:
            from kernel.orchestrator import get_orchestrator
            self._orch = get_orchestrator(edge_llm_url="http://127.0.0.1:11435")
            self._orch.start()
            log.info("GaiaEdgeService — V1520 Orchestrateur démarré (fridge→LLM→action)")
        except Exception as exc:
            log.debug(f"Orchestrateur init: {exc}")
            self._orch = None

        # Bridge mesh → LLM (EventBus)
        threading.Thread(
            target=self._bridge_loop, daemon=True, name="gaia-service-bridge"
        ).start()

    def _bridge_loop(self) -> None:
        """Relay mesh events → EdgeLLM → emit results."""
        try:
            from kernel.eventbus import get_bus
            bus = get_bus()
            bus.subscribe("agent.task.request", self._on_task_request)
            log.info("GaiaEdgeService — EventBus bridge connecté")
        except Exception as exc:
            log.warning(f"EventBus bridge: {exc}")
        while self._running:
            time.sleep(5)

    def _on_task_request(self, event: str, data: Any = None) -> None:
        """Route mesh task → EdgeLLM local (offline)."""
        if self._llm and isinstance(data, dict):
            result = self._llm.chat(data.get("prompt", ""), **{
                k: v for k, v in data.items() if k != "prompt"
            })
            try:
                from kernel.eventbus import get_bus
                get_bus().emit("agent.task.done", {
                    "agent": data.get("agent","unknown"),
                    "source": "gaia_edge_service",
                    "result": result,
                    "ts": time.time(),
                })
            except Exception as exc:
                log.debug(f"emit done: {exc}")

    def _stop_components(self) -> None:
        """Arrêt propre NodeAgent + EdgeLLM."""
        self._running = False
        if self._agent:
            try: self._agent.stop()
            except Exception as exc: log.debug(f"agent stop: {exc}")
        if self._llm:
            try: self._llm.stop()
            except Exception as exc: log.debug(f"llm stop: {exc}")
        if self._orch:
            try: self._orch.stop()
            except Exception as exc: log.debug(f"orch stop: {exc}")
        log.info("GaiaEdgeService — arrêt complet (agent + llm + orchestrator)")

    # ── Service handlers ──
    def SvcStop(self) -> None:
        """Service stop (Windows)."""
        self._stop_components()
        if HAS_PYWIN32:
            win32event.SetEvent(self._stop_event)

    def SvcDoRun(self) -> None:
        """Service start (Windows)."""
        self._running = True
        self._start_components()
        servicemanager.LogInfoMsg(f"{SERVICE_NAME} — service démarré sur {MESH_NODE_IP}")
        # Keep alive
        while self._running:
            time.sleep(1)
        self._stop_components()

    def SvcShutdown(self) -> None:
        """Windows shutdown handler."""
        self._stop_components()

    # ── Debug mode (sans service Windows) ──
    def debug(self) -> None:
        """Mode debug — lance le service en foreground (pas d'installation)."""
        self._running = True
        self._start_components()
        try:
            while self._running:
                time.sleep(1)
        except KeyboardInterrupt:
            self._stop_components()


# ── CLI ──
def _install() -> None:
    """Installe le service Windows (admin requis — une fois)."""
    if not HAS_PYWIN32:
        print("[ERROR] pywin32 requis : pip install pywin32")
        sys.exit(1)
    print(f"[Gaia-Opal V1110] Installation service: {SERVICE_NAME}")
    win32serviceutil.InstallMyService(GaiaEdgeService)
    win32serviceutil.StartService(SERVICE_NAME)
    print(f"[OK] Service {SERVICE_NAME} installé + démarré")


def _start() -> None:
    if HAS_PYWIN32:
        win32serviceutil.StartService(SERVICE_NAME)
        print(f"[OK] Service {SERVICE_NAME} démarré")
    else:
        print("[ERROR] pywin32 requis")


def _stop() -> None:
    if HAS_PYWIN32:
        win32serviceutil.StopService(SERVICE_NAME)
        print(f"[OK] Service {SERVICE_NAME} arrêté")
    else:
        print("[ERROR] pywin32 requis")


def _debug() -> None:
    """Mode debug foreground (sans installation service)."""
    logging.basicConfig(level=logging.INFO)
    svc = GaiaEdgeService()
    svc.debug()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "debug"
    if cmd == "install":
        _install()
    elif cmd == "start":
        _start()
    elif cmd == "stop":
        _stop()
    elif cmd == "debug":
        _debug()
    else:
        print(f"Usage: {sys.argv[0]} [install|start|stop|debug]")
        print("  install — installe service Windows (admin requis)")
        print("  start   — démarre service")
        print("  stop    — arrête service")
        print("  debug   — mode foreground (développement)")
        sys.exit(1)
