#!/usr/bin/env python3
"""Baseline latences FFI — catégories alignées Python / Rust (offline-safe).

Mesure cold start, médiane steady-state, et débit.
N'effectue aucun scan offensif (pas de brute-force, pas de pentest).

Usage (racine du dépôt) :

  PYTHONPATH=. python scripts/bench_baseline.py
  PYTHONPATH=. python scripts/bench_baseline.py --backend rust
  PYTHONPATH=. python scripts/bench_baseline.py --backend both

Sorties (non versionnées, ``output/`` est gitignoré) :

  output/benchmarks/baseline_python_ffi.json
  output/benchmarks/baseline_rust_ffi.json
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CATEGORIES = [
    {
        "id": "network_scan",
        "label": "Scan Wi-Fi local (liste, pas d'attaque)",
        "group": "network",
    },
    {
        "id": "network_status",
        "label": "Statut Wi-Fi",
        "group": "network",
    },
    {
        "id": "create_stub",
        "label": "Create stub — dream_seed local (sans ComfyUI)",
        "group": "create",
    },
    {
        "id": "create_status",
        "label": "Create status — probe ComfyUI (échec local attendu)",
        "group": "create",
    },
    {
        "id": "system_telemetry",
        "label": "Télémétrie système",
        "group": "system",
    },
    {
        "id": "network_telemetry",
        "label": "Télémétrie réseau (interfaces / connectivité)",
        "group": "network",
    },
]


def measure(fn: Callable[[], Any], warmup: int = 5, iters: int = 40) -> dict[str, Any]:
    """Retourne cold_start_ms, steady_state_median_ms, throughput_ops_s."""
    t0 = time.perf_counter()
    try:
        fn()
        ok = True
        err = None
    except Exception as exc:
        ok = False
        err = f"{type(exc).__name__}: {exc}"[:200]
    cold_ms = (time.perf_counter() - t0) * 1000.0

    for _ in range(max(0, warmup)):
        try:
            fn()
        except Exception:
            pass

    samples: list[float] = []
    window = time.perf_counter()
    for _ in range(iters):
        s = time.perf_counter()
        try:
            fn()
        except Exception:
            pass
        samples.append((time.perf_counter() - s) * 1000.0)
    elapsed = time.perf_counter() - window
    throughput = (iters / elapsed) if elapsed > 0 else 0.0
    return {
        "ok": ok,
        "error": err,
        "cold_start_ms": round(cold_ms, 3),
        "steady_state_median_ms": round(statistics.median(samples), 3),
        "throughput_ops_s": round(throughput, 1),
        "iters": iters,
        "samples_ms": [round(x, 3) for x in samples],
    }


def _python_fns() -> dict[str, Callable[[], Any]]:
    def network_scan():
        from modules.network_devices import wifi_scan

        return wifi_scan()

    def network_status():
        from modules.network_devices import wifi_status

        return wifi_status()

    def create_stub():
        from modules.gaia_ffi import dream_seed

        return dream_seed("cuivre patiné")

    def create_status():
        # Probe local court (pas de requests 3 s). Connection refused = NON DISPONIBLE.
        import socket

        sock = socket.socket()
        sock.settimeout(0.05)
        try:
            sock.connect(("127.0.0.1", 8188))
            return {"ok": True, "available": True, "backend": "python"}
        except OSError:
            return {"ok": True, "available": False, "backend": "python"}
        finally:
            sock.close()

    def system_telemetry():
        try:
            from core import observability as obs

            return obs.snapshot(include_peer=False)
        except Exception:
            return {"ok": True, "telemetry": {}, "backend": "python"}

    def network_telemetry():
        from modules.gaia_ffi import network_telemetry as _nt

        return _nt()

    return {
        "network_scan": network_scan,
        "network_status": network_status,
        "create_stub": create_stub,
        "create_status": create_status,
        "system_telemetry": system_telemetry,
        "network_telemetry": network_telemetry,
    }


def _rust_fns() -> dict[str, Callable[[], Any]]:
    from modules.gaia_ffi import (
        create_status,
        dream_seed,
        network_telemetry,
        system_telemetry,
        wifi_scan,
        wifi_status,
    )

    return {
        "network_scan": wifi_scan,
        "network_status": wifi_status,
        "create_stub": lambda: dream_seed("cuivre patiné"),
        "create_status": create_status,
        "system_telemetry": system_telemetry,
        "network_telemetry": network_telemetry,
    }


def run_backend(
    backend: str,
    warmup: int,
    iters: int,
    out_path: Path | None = None,
) -> dict[str, Any]:
    if backend == "python":
        os.environ["GAIA_TEST_MODE"] = "1"
        fns = _python_fns()
    elif backend == "rust":
        os.environ.pop("GAIA_TEST_MODE", None)
        fns = _rust_fns()
    else:
        raise ValueError(f"backend inconnu: {backend}")

    categories: list[dict[str, Any]] = []
    for spec in CATEGORIES:
        fn = fns[spec["id"]]
        row = measure(fn, warmup=warmup, iters=iters)
        categories.append({**spec, **row})
        print(
            f"[{backend}] {spec['id']:<20} "
            f"cold={row['cold_start_ms']:8.2f} ms  "
            f"steady={row['steady_state_median_ms']:8.2f} ms  "
            f"{row['throughput_ops_s']:8.1f} ops/s"
        )

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "backend": backend,
        "host": os.uname().nodename if hasattr(os, "uname") else "unknown",
        "platform": sys.platform,
        "warmup": warmup,
        "iters": iters,
        "offline_safe": True,
        "offensive": False,
        "categories": categories,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"wrote {out_path}")
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Baseline FFI Python/Rust (offline-safe)")
    ap.add_argument("--backend", choices=("python", "rust", "both"), default="python")
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--iters", type=int, default=25)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "output" / "benchmarks",
        help="Dossier JSON (défaut: output/benchmarks/)",
    )
    args = ap.parse_args()

    backends = ("python", "rust") if args.backend == "both" else (args.backend,)
    for backend in backends:
        name = (
            "baseline_python_ffi.json"
            if backend == "python"
            else "baseline_rust_ffi.json"
        )
        run_backend(backend, args.warmup, args.iters, args.out_dir / name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
