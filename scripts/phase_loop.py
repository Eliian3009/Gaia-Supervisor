#!/usr/bin/env python3
"""Boucle phase : benchmark + review + tests ciblés.

Usage:
    python scripts/phase_loop.py --phase v1.1.1
    python scripts/phase_loop.py --phase all
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PHASE_TESTS = {
    "v1.1.1": ["tests/test_oauth_skeleton.py"],
    "v1.2": ["tests/test_oauth_skeleton.py", "tests/test_v2_skeleton.py"],
    "v1.1": ["tests/test_oauth_skeleton.py"],
    "v2.0": ["tests/test_v2_skeleton.py"],
}


def _run(cmd: list[str]) -> int:
    print(f"\n>>> {' '.join(cmd)}")
    return subprocess.call(cmd, cwd=ROOT)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="all", help="v1.1.1 | v1.2 | v1.1 | v2.0 | all")
    args = ap.parse_args()
    phases = ["v1.1.1", "v1.2", "v1.1", "v2.0"] if args.phase == "all" else [args.phase]
    fail = 0
    for phase in phases:
        print(f"\n{'='*60}\n  PHASE {phase}\n{'='*60}")
        if _run([sys.executable, "scripts/review_loop.py"]) != 0:
            fail = 1
        if _run([sys.executable, "scripts/benchmark_loop.py"]) != 0:
            fail = 1
        for tf in PHASE_TESTS.get(phase, []):
            tpath = ROOT / tf
            if tpath.exists():
                if _run([sys.executable, "-m", "pytest", str(tpath), "-q", "--tb=line"]) != 0:
                    fail = 1
    return fail


if __name__ == "__main__":
    raise SystemExit(main())
