#!/usr/bin/env python3
"""Exporte une trace Gaia-Opal au format STS (Hugging Face agent-traces).

Usage:
  python scripts/export_agent_trace.py --demo
  python scripts/export_agent_trace.py --from-json path/to/cycle_result.json
  python scripts/export_agent_trace.py --goal "Tester réseau RJ45" --demo-cycle

Sortie par défaut: D:\\Gaia\\traces\\export\\<session_id>.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401

from gaia_trace_export import (  # noqa: E402
    export_cycle_result,
    export_cycle_to_file,
    load_filters,
    status,
    write_trace_jsonl,
)


def _demo_cycle_result() -> dict:
    return {
        "status": "sim_success",
        "goal": "Vérifier cluster Ollama Puissance ↔ Mini-PC",
        "history": [
            {
                "name": "omniroute",
                "args": {"prompt": "ping", "strategy": "mesh-puissance"},
                "status": "success",
                "result": {"ok": True, "route": "10.0.0.1:11434"},
                "duration_ms": 42,
            },
            {
                "name": "cluster-status",
                "args": {},
                "status": "success",
                "result": {"ok": True, "nodes": ["10.0.0.1", "10.0.0.2"]},
                "duration_ms": 18,
            },
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Export trace Gaia → STS JSONL")
    ap.add_argument("--demo", action="store_true", help="Export cycle SIM démo")
    ap.add_argument("--demo-cycle", action="store_true", help="Alias --demo")
    ap.add_argument("--from-json", type=Path, help="Fichier JSON cycle_result agent_loop")
    ap.add_argument("--goal", type=str, default="", help="Objectif (avec --demo-cycle)")
    ap.add_argument("--out", type=Path, help="Fichier .jsonl de sortie")
    ap.add_argument("--show-filters", action="store_true", help="Affiche agent_trace_filters.json")
    ap.add_argument("--status", action="store_true", help="Statut module export")
    args = ap.parse_args()

    if args.status:
        print(json.dumps(status(), indent=2, ensure_ascii=False))
        return 0

    if args.show_filters:
        print(json.dumps(load_filters(), indent=2, ensure_ascii=False))
        return 0

    if args.from_json:
        data = json.loads(args.from_json.read_text(encoding="utf-8"))
        if args.out:
            lines = export_cycle_result(data)
            res = write_trace_jsonl(args.out, lines)
        else:
            res = export_cycle_to_file(data)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("ok") else 1

    if args.demo or args.demo_cycle:
        data = _demo_cycle_result()
        if args.goal:
            data["goal"] = args.goal
        if args.out:
            lines = export_cycle_result(data)
            res = write_trace_jsonl(args.out, lines)
        else:
            res = export_cycle_to_file(data)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("ok") else 1

    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
