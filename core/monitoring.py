"""
core/monitoring.py — Collecteur métriques + health endpoint HTTP (V900.1).

Expose des métriques système (CPU/GPU/mesh) via HTTP (Prometheus-ready)
pour l'observabilité Gaia-Opal en production.

Trust=0 : aucune donnée sensible exposée. Métriques hardware only (CPU%, RAM, GPU).

Endpoints:
  GET /health        → status global (ok + nœuds mesh)
  GET /metrics       → format Prometheus (text/plain)
  GET /metrics/json  → JSON structured (pour GaiaExpertShell UI)

Usage (kernel/boot.py):
    from core.monitoring import start_monitoring
    start_monitoring()  # serveur HTTP :5500
"""
from __future__ import annotations

import os
import time
import json
import threading
import logging
import socket
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

log = logging.getLogger("gaia.core.monitoring")

# ── Config (gaia.json → gc.cfg) ──
MONITOR_PORT = int(os.environ.get("GAIA_MONITOR_PORT", "5500"))
MONITOR_HOST = os.environ.get("GAIA_MONITOR_HOST", "127.0.0.1")
COLLECT_INTERVAL = float(os.environ.get("GAIA_MONITOR_INTERVAL", "5.0"))  # secondes


@dataclass
class SystemMetrics:
    """Métriques système — Trust=0 (hardware only)."""
    ts: float
    hostname: str
    cpu_percent: float
    cpu_count: int
    ram_used_mb: int
    ram_percent: float
    disk_percent: float
    disk_total_gb: float
    disk_used_gb: float
    gpu_available: bool = False
    gpu_util: float = 0.0
    gpu_mem_used_mb: float = 0.0
    gpu_mem_percent: float = 0.0
    mesh_nodes: int = 0
    mesh_status: str = "unknown"


class MetricsCollector(threading.Thread):
    """Collecte métriques système + mesh → thread daemon."""

    def __init__(self, host: str = MONITOR_HOST, port: int = MONITOR_PORT) -> None:
        super().__init__(daemon=True, name="gaia-monitor-collector")
        self._host = host
        self._port = port
        self._running = False
        self._latest: SystemMetrics | None = None
        self._lock = threading.Lock()
        self._http_server: HTTPServer | None = None

    def start(self) -> None:
        """Démarre collecteur + serveur HTTP."""
        if self._running:
            return
        self._running = True
        threading.Thread.start(self)  # Thread.start() (not self.start)
        # 2. Serveur HTTP (thread daemon)
        self._start_http_server()
        log.info(f"MetricsCollector — HTTP {self._host}:{self._port}/metrics")

    def stop(self) -> None:
        """Arrêt propre."""
        self._running = False
        if self._http_server:
            try:
                self._http_server.shutdown()
            except Exception:
                pass
        log.info("MetricsCollector — arrêt")

    def latest_metrics(self) -> SystemMetrics | None:
        """Retourne les dernières métriques collectées."""
        with self._lock:
            return self._latest

    def status(self) -> dict[str, Any]:
        lm = self.latest_metrics()
        return {
            "ok": lm is not None,
            "host": self._host,
            "port": self._port,
            "running": self._running,
            "latest_ts": lm.ts if lm else None,
        }

    def run(self) -> None:
        """Boucle collecte — toutes les COLLECT_INTERVAL secondes."""
        while self._running:
            try:
                metrics = self._collect_metrics()
                with self._lock:
                    self._latest = metrics
            except Exception as exc:
                log.debug(f"collect: {exc}")
            time.sleep(COLLECT_INTERVAL)

    # ── Collecte ──
    def _collect_metrics(self) -> SystemMetrics:
        """Collecte CPU/RAM/disk/GPU/mesh Trust=0."""
        cpu_percent = 0.0
        cpu_count = 0
        ram_used_mb = 0
        ram_percent = 0.0
        disk_percent = 0.0
        disk_total_gb = 0.0
        disk_used_gb = 0.0
        gpu_available = False
        gpu_util = 0.0
        gpu_mem_used_mb = 0.0
        gpu_mem_percent = 0.0

        try:
            import psutil
            cpu_percent = psutil.cpu_percent(interval=0.5)
            cpu_count = psutil.cpu_count(logical=True) or 0
            vm = psutil.virtual_memory()
            ram_used_mb = vm.used // (1024 * 1024)
            ram_percent = vm.percent
            # Disque systeme : 'C:\\' sous Windows, '/' sous POSIX.
            _disk_root = "C:\\" if os.name == "nt" else "/"
            disk = psutil.disk_usage(_disk_root)
            disk_percent = disk.percent
            disk_total_gb = disk.total / (1024**3)
            disk_used_gb = disk.used / (1024**3)
        except ImportError:
            log.debug("psutil absent — métriques partielles")
        except Exception as _exc:
            # Windows : psutil.disk_usage('/') leve FileNotFoundError -> on degrade
            # proprement sans tuer le collecteur (sinon /metrics/json reste 503).
            log.debug(f"metrics partial: {_exc}")

        # GPU (RTX 4070 Ti — utilisation pynvml ou nvidia-smi)
        try:
            import pynvml
            pynvml.nvmlInit()
            try:
                handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                util = pynvml.nvmlDeviceGetUtilizationInfo(handle)
                gpu_util = util.gpu
                mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
                gpu_mem_used_mb = mem.used / (1024 * 1024)
                gpu_mem_percent = mem.percent if mem.total > 0 else 0.0
                gpu_available = True
            finally:
                pynvml.nvmlShutdown()
        except (ImportError, Exception):
            # Fallback nvidia-smi (subprocess)
            try:
                result = subprocess.run(
                    ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total",
                     "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=3
                )
                if result.returncode == 0 and result.stdout.strip():
                    parts = result.stdout.strip().split(",")
                    gpu_available = True
                    gpu_util = float(parts[0].strip())
                    gpu_mem_used_mb = float(parts[1].strip()) / 1024
                    total = float(parts[2].strip()) / 1024
                    gpu_mem_percent = (gpu_mem_used_mb / total * 100) if total > 0 else 0.0
            except Exception:
                log.debug("GPU non-détecté — sandbox")

        # Mesh nodes (via recovery singleton)
        mesh_nodes = 0
        mesh_status = "unknown"
        try:
            from kernel.mesh_recovery import get_recovery
            recovery = get_recovery()
            recovery.health_check()  # force refresh
            mini_state = recovery.link_status(recovery._mini_ip)
            pc_state = recovery.link_status(recovery._pc_ip)
            mesh_nodes = sum(1 for s in [mini_state, pc_state] if s and s.up)
            mesh_status = "healthy" if mesh_nodes >= 2 else ("partial" if mesh_nodes >= 1 else "down")
        except Exception as exc:
            log.debug(f"mesh metrics: {exc}")

        return SystemMetrics(
            ts=time.time(),
            hostname=socket.gethostname(),
            cpu_percent=cpu_percent,
            cpu_count=cpu_count,
            ram_used_mb=ram_used_mb,
            ram_percent=ram_percent,
            disk_percent=disk_percent,
            disk_total_gb=round(disk_total_gb, 1),
            disk_used_gb=round(disk_used_gb, 1),
            gpu_available=gpu_available,
            gpu_util=gpu_util,
            gpu_mem_used_mb=round(gpu_mem_used_mb, 1),
            gpu_mem_percent=round(gpu_mem_percent, 1),
            mesh_nodes=mesh_nodes,
            mesh_status=mesh_status,
        )

    # ── HTTP Server ──
    def _start_http_server(self) -> None:
        """Serveur HTTP minimal — endpoints /health + /metrics."""
        collector = self

        class MonitorHandler(BaseHTTPRequestHandler):
            def log_message(self, fmt: str, *args) -> None:
                pass  # silence logs HTTP

            def _send_json(self, code: int, data: dict) -> None:
                body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _send_text(self, code: int, text: str) -> None:
                body = text.encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self) -> None:
                if self.path == "/health":
                    m = collector.latest_metrics()
                    health = {
                        "ok": True if m else False,
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "mesh_nodes": m.mesh_nodes if m else 0,
                        "gpu_available": m.gpu_available if m else False,
                    }
                    self._send_json(200, health)
                elif self.path == "/metrics/json":
                    m = collector.latest_metrics()
                    if m:
                        self._send_json(200, asdict(m))
                    else:
                        self._send_json(503, {"ok": False, "error": "no metrics available"})
                elif self.path == "/metrics":
                    m = collector.latest_metrics()
                    if not m:
                        self._send_text(503, "# no metrics")
                        return
                    lines = [
                        "# HELP gaia_cpu_percent CPU utilisation Gaia",
                        "# TYPE gaia_cpu_percent gauge",
                        f"gaia_cpu_percent{{host=\"{m.hostname}\"}} {m.cpu_percent}",
                        f"# TYPE gaia_cpu_count gauge",
                        f"gaia_cpu_count{{host=\"{m.hostname}\"}} {m.cpu_count}",
                        f"# TYPE gaia_ram_percent gauge",
                        f"gaia_ram_percent{{host=\"{m.hostname}\"}} {m.ram_percent}",
                        f"# TYPE gaia_disk_percent gauge",
                        f"gaia_disk_percent{{host=\"{m.hostname}\"}} {m.disk_percent}",
                        f"# TYPE gaia_gpu_util gauge",
                        f"gaia_gpu_util{{host=\"{m.hostname}\"}} {m.gpu_util}",
                        f"# TYPE gaia_gpu_mem_used_mb gauge",
                        f"gaia_gpu_mem_used_mb{{host=\"{m.hostname}\"}} {m.gpu_mem_used_mb}",
                        f"# TYPE gaia_mesh_nodes gauge",
                        f"gaia_mesh_nodes{{host=\"{m.hostname}\"}} {m.mesh_nodes}",
                        f"# TYPE gaia_mesh_status gauge",
                        f'gaia_mesh_status{{status="{m.mesh_status}"}} '
                        f'{({"down": 0, "partial": 1, "healthy": 2}.get(m.mesh_status, 0))}',
                    ]
                    self._send_text(200, "\n".join(lines) + "\n")
                else:
                    self._send_json(404, {"ok": False, "error": "not found"})

        try:
            self._http_server = HTTPServer(
                (self._host, self._port), MonitorHandler
            )
            http_thread = threading.Thread(
                target=self._http_server.serve_forever, daemon=True
            )
            http_thread.start()
        except OSError as exc:
            log.warning(f"HTTP server {self._host}:{self._port} — {exc}")
            self._http_server = None


# ── Module API ──
_collector: MetricsCollector | None = None
_lock = threading.Lock()


def get_monitor() -> MetricsCollector:
    """Singleton MetricsCollector."""
    global _collector
    with _lock:
        if _collector is None:
            _collector = MetricsCollector()
        return _collector


def start_monitoring(host: str = MONITOR_HOST, port: int = MONITOR_PORT) -> MetricsCollector:
    """Démarre le moniteur — appelé par kernel/boot.py."""
    mon = get_monitor()
    mon.start()
    log.info(f"Monitoring started — GET http://{host}:{port}/health | /metrics")
    return mon


def stop_monitoring() -> None:
    """Arrêt propre — appelé par kernel/shutdown."""
    global _collector
    if _collector:
        _collector.stop()
    _collector = None


# ── subprocess (lazy import pour avoid circular) ──
import subprocess  # noqa: E402


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    mon = start_monitoring()
    time.sleep(3)
    print("Status:", mon.status())
    m = mon.latest_metrics()
    if m:
        print(f"CPU: {m.cpu_percent}% | RAM: {m.ram_percent}% | GPU: {m.gpu_util}% | Mesh: {m.mesh_status}")
    # Test HTTP endpoint
    import urllib.request
    try:
        health = json.loads(urllib.request.urlopen(f"http://{mon._host}:{mon._port}/health", timeout=2).read())
        print(f"HTTP /health: {health}")
    except Exception as exc:
        print(f"HTTP /health error (sandbox): {exc}")
    mon.stop()
