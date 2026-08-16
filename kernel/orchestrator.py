#!/usr/bin/env python3
"""
kernel/orchestrator.py — Orchestrateur EventBus V1520.

Chaîne d'émergence comportementale Gaia :
  Frigate detection → EventBus → Edge LLM (local) → raisonnement → décision autorité

Trust=0 — aucun token cloud. Le LLM Edge (Q4_K_M) raisonne localement.

Flux :
  1. frigate.event.new     → (détection présence)
  2.   → V1520 raisonne LLM Edge : "qui est-ce ? qu'agit-il ?"
  3.   → décision : agent.task.request {action, params}
  4.   → exécution locale (lumière, alerte, capture)
  5.   → frigate.event.end / agent.task.done

Usage :
    python kernel/orchestrator.py --once
    python kernel/orchestrator.py daemon
"""
import os
import sys
import time
import json
import logging
import threading
from typing import Any, Optional, Callable

log = logging.getLogger("gaia.kernel.orchestrator")

# ── Config ──
DEFAULT_EDGE_LLM_URL = os.environ.get("GAIA_EDGE_LLM_URL", "http://127.0.0.1:11435")
REASONING_TEMPLATE = """
Tu es Gaia-Opal Edge Orchestrator. Ton rôle : analyser une détection Frigate et décider d'une action.

Contexte :
- Camera : {camera}
- Objet détecté : {label} (confiance: {score}/1.0)
- Timestamp : {ts_iso}
- Zone réseau : 10.0.0.0/24 (RF45)

Instructions :
  • Si label=person et confiance>0.8 → retourne JSON {{action: "presence.ack", confidence: score}}
  • Si label=person et confiance<0.5 → retourne JSON {{action: "presence.ignore", confidence: score}}
  • Si label=cat|dog|bird → retourne JSON {{action: "presence.pet_observed", confidence: score}}
  • Sinon → retourne JSON {{action: "observe", confidence: score}}

Retourne UNIQUEMENT le JSON, rien d'autre.
"""

# Actions locales possibles (Trust=0 — pas de secret)
LOCAL_ACTIONS = {
    "presence.ack":           {"name": "Presence confirmée", "severity": "info"},
    "presence.ignore":        {"name": "Présence probable — ignorée", "severity": "debug"},
    "presence.pet_observed":  {"name": "Animal observé", "severity": "info"},
    "camera.snapshot":        {"name": "Snapshot caméra", "severity": "info"},
    "alert":                  {"name": "Alerte envoyer", "severity": "warn"},
    "observe":                {"name": "Observation continue", "severity": "debug"},
}


class Orchestrator:
    """Orchestrateur EventBus — Frigate → Edge LLM → Action.

    S'abonne aux events :
      - frigate.event.new   (nouvelle détection)
      - agent.task.response (réponse LLM)

    Publie :
      - agent.task.request  (request LLM reasoning)
      - gaia.action.execute (action locale à exécuter)
    """

    def __init__(self, edge_llm_url: str = DEFAULT_EDGE_LLM_URL, bus: Any = None) -> None:
        self.edge_llm_url = edge_llm_url
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._bus = bus
        self._seen_tasks: set[str] = set()
        self._stats = {"events": 0, "tasks": 0, "actions": 0, "llm_calls": 0}
        self._event_handlers: dict[str, Callable] = {}

    def _get_bus(self):
        """Lazy EventBus singleton."""
        if self._bus:
            return self._bus
        try:
            from kernel.eventbus import get_bus
            self._bus = get_bus()
            return self._bus
        except Exception:
            return None

    def _call_edge_llm(self, prompt: str, timeout: float = 10.0) -> str:
        """Appelle le Edge LLM local (Q4_K_M :11435) pour raisonner.

        Trust=0 — local, fallback si unavailable.
        """
        self._stats["llm_calls"] += 1
        try:
            import urllib.request
            req = urllib.request.Request(
                f"{self.edge_llm_url}/chat",
                data=json.dumps({"prompt": prompt}).encode("utf-8"),
                headers={"Content-Type": "application/json", "Accept": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
                return data.get("response", data.get("answer", ""))
        except Exception as exc:
            log.debug(f"[V1520] Edge LLM unavailable: {exc}")
            return ""

    def _reason_about_detection(self, event: dict) -> dict:
        """Raisone une détection Frigate via Edge LLM → décision JSON."""
        camera = event.get("camera", "usb")
        label = event.get("label", "unknown")
        score = float(event.get("score", 0.0))
        ts = event.get("ts", time.time())
        from datetime import datetime
        ts_iso = datetime.utcfromtimestamp(ts).isoformat() + "Z"

        prompt = REASONING_TEMPLATE.format(
            camera=camera, label=label, score=score, ts_iso=ts_iso
        )
        raw = self._call_edge_llm(prompt)

        # Parse JSON response (LLM peut raconter)
        try:
            decision = json.loads(raw.strip().strip("`").removeprefix("json").strip())
            assert "action" in decision, "missing action"
            assert "confidence" in decision, "missing confidence"
        except (json.JSONDecodeError, AssertionError, ValueError):
            # Fallback rule engine (si LLM ko ou réponse invalide)
            log.warning(f"[V1520] LLM parse failed — fallback rules. raw[:80]={raw[:80]!r}")
            decision = self._fallback_rules(label, score)

        return {
            "action": decision["action"],
            "confidence": float(decision.get("confidence", score)),
            "source": "edge_llm" if raw else "rules",
            "label": label,
            "score": score,
        }

    def _fallback_rules(self, label: str, score: float) -> dict:
        """Fallback rule engine (si LLM unreachable ou parse error).

        Deterministic — Trust=0, no cloud dependency.
        """
        if label == "person" and score > 0.8:
            return {"action": "presence.ack", "confidence": score}
        if label == "person" and score < 0.5:
            return {"action": "presence.ignore", "confidence": score}
        if label in ("cat", "dog", "bird"):
            return {"action": "presence.pet_observed", "confidence": score}
        return {"action": "observe", "confidence": score}

    def _handle_fridge_event(self, event: str, data: Any) -> None:
        """Handler : frigate.event.new (alias fridge.event.new) → reason → emit gaia.action.execute."""
        if event not in ("frigate.event.new", "fridge.event.new"):
            return
        if not isinstance(data, dict):
            return
        task_id = data.get("event_id", str(time.time()))
        if task_id in self._seen_tasks:
            return
        self._seen_tasks.add(task_id)
        self._stats["events"] += 1

        # 1. Raisone
        decision = self._reason_about_detection(data)
        action = decision["action"]

        # 2. Emit gaia.action.execute (locale — Trust=0)
        action_info = LOCAL_ACTIONS.get(action, {"name": action, "severity": "info"})
        if action != "observe":
            self._stats["actions"] += 1
            bus = self._get_bus()
            if bus:
                bus.emit("gaia.action.execute", {
                    "action": action,
                    "confidence": decision["confidence"],
                    "label": data.get("label"),
                    "camera": data.get("camera"),
                    "severity": action_info["severity"],
                    "description": action_info["name"],
                    "source": "V1520-orchestrator",
                    "ts": time.time(),
                })
            log.info(f"[V1520] Action: {action} ({action_info['name']}) — conf={decision['confidence']:.2f}")
        else:
            log.debug(f"[V1520] Observe-only: {data.get('label')}")

    def register(self) -> None:
        """S'abonne aux events EventBus."""
        bus = self._get_bus()
        if not bus:
            log.warning("[V1520] EventBus unavailable — orchestrator offline (sandbox OK)")
            return
        bus.subscribe("fridge.event.new", self._handle_fridge_event)
        bus.subscribe("frigate.event.new", self._handle_fridge_event)
        # Backward-compat: frigate.event.new
        log.info("[V1520] Orchestrator — EventBus handlers registered")

    def start(self) -> None:
        """Démarre en tant que daemon thread (EventBus listeners)."""
        self._running = True
        self.register()
        log.info(f"[V1520] Orchestrateur démarré (edge_llm={self.edge_llm_url})")

    def stop(self) -> None:
        self._running = False
        bus = self._get_bus()
        if bus:
            try:
                bus.unsubscribe("frigate.event.new", self._handle_fridge_event)
                bus.unsubscribe("fridge.event.new", self._handle_fridge_event)
            except Exception:
                pass
        log.info("[V1520] Orchestrateur arrêté")

    def status(self) -> dict:
        return {
            "ok": self._running,
            "edge_llm_url": self.edge_llm_url,
            "handlers": ["fridge.event.new", "frigate.event.new"],
            "stats": self._stats,
            "actions_available": list(LOCAL_ACTIONS.keys()),
        }

    # ── Manual trigger (CLI --once) ──
    def process_detection_once(self, label: str = "person", score: float = 0.92,
                                camera: str = "usb") -> dict:
        """Process a single detection (for CLI testing)."""
        event = {"event_id": f"manual-{time.time()}", "camera": camera, "label": label,
                 "score": score, "ts": time.time()}
        bus = self._get_bus()
        if bus:
            bus.subscribe("gaia.action.execute", lambda e,d: print(f"  → ACTION: {d}"))
        self._handle_fridge_event("fridge.event.new", event)
        return self.status()


def get_orchestrator(edge_llm_url: str = None, bus: Any = None) -> Orchestrator:
    """Factory singleton (module-level)."""
    return Orchestrator(edge_llm_url or DEFAULT_EDGE_LLM_URL, bus=bus)


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "--once"
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
    o = get_orchestrator()

    if cmd == "--once":
        print("[V1520] Test detection (person, 0.92) → Edge LLM reasoning + action...")
        s = o.process_detection_once(label="person", score=0.92)
        print(f"[V1520] Stats: {s['stats']}")
        print(f"[V1520] Actions: {s['actions_available']}")
        return 0
    elif cmd == "daemon":
        o.start()
        print(f"[V1520] Orchestrateur daemon — {o.edge_llm_url} (Ctrl+C)")
        try:
            while o._running: time.sleep(1)
        except KeyboardInterrupt:
            o.stop()
        return 0
    elif cmd == "status":
        s = o.status()
        print(json.dumps(s, indent=2, default=str))
        return 0
    print(f"Usage: {sys.argv[0]} [--once|daemon|status]")
    return 1


if __name__ == "__main__":
    sys.exit(main())
