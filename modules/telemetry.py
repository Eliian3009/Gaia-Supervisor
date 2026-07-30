"""
telemetry.py - Métriques & Observabilité M11 (Gaia-Supervisor)
Learning log structuré + métriques système + export Prometheus
"""
import sys
import time
import json
import threading
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
from collections import defaultdict

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gaia_common as gc


@dataclass
class TelemetryEvent:
    """Événement télémétrie unique."""
    ts: float = field(default_factory=time.time)
    source: str = ""
    kind: str = ""           # llm_call, action, eval, error, energy
    data: dict = field(default_factory=dict)
    duration_ms: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    model: str = ""
    success: bool = True
    error: str = ""


class TelemetryCollector:
    """Collecteur thread-safe d'événements télémétrie."""
    
    def __init__(self):
        self._lock = threading.Lock()
        self._events: List[TelemetryEvent] = []
        self._counters = defaultdict(int)
        self._gauges: Dict[str, float] = {}
        self._max_events = 10000
    
    def record(self, event: TelemetryEvent):
        with self._lock:
            self._events.append(event)
            if len(self._events) > self._max_events:
                self._events = self._events[-self._max_events:]
            # Compteurs auto
            self._counters[f"{event.source}.{event.kind}"] += 1
            if not event.success:
                self._counters[f"{event.source}.{event.kind}.error"] += 1
    
    def record_llm_call(self, source: str, model: str, tokens_in: int, tokens_out: int,
                        duration_ms: int, success: bool = True, error: str = ""):
        """Enregistre un appel LLM (tokens, latence, modèle)."""
        self.record(TelemetryEvent(
            source=source, kind="llm_call", model=model,
            tokens_in=tokens_in, tokens_out=tokens_out,
            duration_ms=duration_ms, success=success, error=error
        ))
    
    def record_action(self, source: str, action: str, duration_ms: int,
                      success: bool = True, error: str = "", **data):
        """Enregistre une action (tool call, API, etc.)."""
        self.record(TelemetryEvent(
            source=source, kind=action, duration_ms=duration_ms,
            success=success, error=error, data=data
        ))
    
    def record_eval(self, source: str, decision: str, judge_score: float,
                    flaws_count: int, duration_ms: int):
        """Enregistre une auto-évaluation M14."""
        self.record(TelemetryEvent(
            source=source, kind="auto_eval",
            data={"decision": decision, "judge_score": judge_score, "flaws": flaws_count},
            duration_ms=duration_ms
        ))
    
    def record_energy(self, source: str, component: str, duration_ms: int, estimated_watts: float):
        """Enregistre consommation énergétique estimée."""
        joules = (duration_ms / 1000.0) * estimated_watts
        self.record(TelemetryEvent(
            source=source, kind="energy",
            data={"component": component, "joules": joules, "watts": estimated_watts},
            duration_ms=duration_ms
        ))
    
    def get_counters(self) -> dict:
        with self._lock:
            return dict(self._counters)
    
    def get_recent(self, n: int = 100) -> List[TelemetryEvent]:
        with self._lock:
            return self._events[-n:]
    
    def get_summary(self) -> dict:
        """Résumé agrégé pour dashboard /export Prometheus."""
        with self._lock:
            events = self._events
        if not events:
            return {"events_total": 0}
        
        total = len(events)
        by_kind = defaultdict(int)
        by_source = defaultdict(int)
        total_tokens = 0
        total_duration = 0
        errors = 0
        
        for e in events:
            by_kind[e.kind] += 1
            by_source[e.source] += 1
            total_tokens += e.tokens_in + e.tokens_out
            total_duration += e.duration_ms
            if not e.success:
                errors += 1
        
        return {
            "events_total": total,
            "by_kind": dict(by_kind),
            "by_source": dict(by_source),
            "total_tokens": total_tokens,
            "avg_duration_ms": total_duration / total if total else 0,
            "error_rate": errors / total if total else 0,
            "uptime_s": time.time() - events[0].ts if events else 0
        }
    
    def export_prometheus(self) -> str:
        """Format Prometheus text exposition."""
        summary = self.get_summary()
        lines = [
            f'# HELP gaia_events_total Total events collected',
            f'# TYPE gaia_events_total counter',
            f'gaia_events_total {summary["events_total"]}',
            f'# HELP gaia_total_tokens Total LLM tokens (in+out)',
            f'# TYPE gaia_total_tokens counter',
            f'gaia_total_tokens {summary["total_tokens"]}',
            f'# HELP gaia_error_rate Error rate',
            f'# TYPE gaia_error_rate gauge',
            f'gaia_error_rate {summary["error_rate"]:.4f}',
            f'# HELP gaia_avg_duration_ms Average event duration',
            f'# TYPE gaia_avg_duration_ms gauge',
            f'gaia_avg_duration_ms {summary["avg_duration_ms"]:.1f}',
        ]
        for kind, count in summary["by_kind"].items():
            lines.append(f'gaia_events_by_kind{{kind="{kind}"}} {count}')
        for source, count in summary["by_source"].items():
            lines.append(f'gaia_events_by_source{{source="{source}"}} {count}')
        return "\n".join(lines) + "\n"


# Singleton global
_telemetry = None
_telemetry_lock = threading.Lock()


def get_telemetry() -> TelemetryCollector:
    global _telemetry
    with _telemetry_lock:
        if _telemetry is None:
            _telemetry = TelemetryCollector()
        return _telemetry


# Helpers pratiques
def record_llm_call(source: str, model: str, tokens_in: int, tokens_out: int,
                    duration_ms: int, success: bool = True, error: str = ""):
    get_telemetry().record_llm_call(source, model, tokens_in, tokens_out, duration_ms, success, error)


def record_action(source: str, action: str, duration_ms: int,
                  success: bool = True, error: str = "", **data):
    get_telemetry().record_action(source, action, duration_ms, success, error, **data)


def record_eval(source: str, decision: str, judge_score: float, flaws_count: int, duration_ms: int):
    get_telemetry().record_eval(source, decision, judge_score, flaws_count, duration_ms)


def record_energy(source: str, component: str, duration_ms: int, estimated_watts: float):
    get_telemetry().record_energy(source, component, duration_ms, estimated_watts)


# Endpoint FastAPI pour export
def get_telemetry_endpoints(app):
    """Ajoute les endpoints /api/telemetry/* à l'app FastAPI."""
    from fastapi import Response
    from fastapi.responses import PlainTextResponse
    
    @app.get("/api/telemetry/summary")
    def api_telemetry_summary():
        return get_telemetry().get_summary()
    
    @app.get("/api/telemetry/recent")
    def api_telemetry_recent(n: int = 100):
        events = get_telemetry().get_recent(n)
        return [asdict(e) for e in events]
    
    @app.get("/api/telemetry/prometheus", response_class=PlainTextResponse)
    def api_telemetry_prometheus():
        return get_telemetry().export_prometheus()
    
    @app.get("/api/telemetry/counters")
    def api_telemetry_counters():
        return get_telemetry().get_counters()


# Test ad-hoc
if __name__ == "__main__":
    tel = TelemetryCollector()
    tel.record_llm_call("test", "qwen2.5:3b", 100, 50, 200, True)
    tel.record_action("test", "rag_search", 50, True, query="test")
    tel.record_eval("test", "accept", 0.85, 0, 100)
    tel.record_energy("test", "gpu", 2000, 150.0)
    gc.log_event("auto", "Summary:", tel.get_summary(), "info")
    gc.log_event("auto", "Counters:", tel.get_counters(), "info")
    gc.log_event("auto", "Prometheus:\n", tel.export_prometheus(), "info")