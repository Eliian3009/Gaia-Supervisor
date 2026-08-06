#!/usr/bin/env python3
"""Orchestrateur phases de correction — chaîne toutes les phases + rapport.

Usage:
    python scripts/phase_correction_runner.py --all
    python scripts/phase_correction_runner.py --phase phase0 --screenshots
    python scripts/phase_correction_runner.py --all --screenshots --skip-optional
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "PHASE-CORRECTION-latest.md"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.phase_correction_agents import CORRECTION_PHASES, CorrectionPhase, PhaseStep, get_phase  # noqa: E402


def _env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("GAIA_BASE", str(ROOT))
    env.setdefault("PYTHONPATH", f"{ROOT}{os.pathsep}{ROOT / 'core'}{os.pathsep}{ROOT / 'modules'}")
    env.setdefault("GAIA_AUTOPILOT", "1")
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    env.setdefault("GAIA_SIM", "1")
    env.setdefault("GAIA_CRG_BACKEND", "real")
    env.setdefault("GAIA_OPENSHIP_BACKEND", "real")
    env.setdefault("GAIA_RUVIEW_BACKEND", "real")
    env.setdefault("GAIA_WORLDMONITOR_BACKEND", "real")
    env.setdefault("GAIA_ORCA_BACKEND", "real")
    return env


def _run_step(step: PhaseStep) -> tuple[bool, str, float]:
    t0 = time.perf_counter()
    env = _env()
    cmd: list[str]

    if step.kind == "review":
        cmd = [sys.executable, str(ROOT / "scripts" / "review_loop.py")]
    elif step.kind == "benchmark":
        cmd = [sys.executable, str(ROOT / "scripts" / "benchmark_loop.py")]
    elif step.kind == "pytest":
        target = ROOT / step.target
        cmd = [sys.executable, "-m", "pytest", str(target), "-q", "--tb=line"]
    elif step.kind == "script":
        parts = step.target.split()
        cmd = [sys.executable, str(ROOT / parts[0]), *parts[1:]]
    elif step.kind == "screenshot":
        cmd = [sys.executable, str(ROOT / step.target)]
    else:
        return False, f"kind inconnu: {step.kind}", 0.0

    print(f"\n>>> {' '.join(cmd)}")
    try:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
        elapsed = time.perf_counter() - t0
        out = (proc.stdout or "") + (proc.stderr or "")
        tail = "\n".join(out.strip().splitlines()[-8:])
        ok = proc.returncode == 0
        status = "PASS" if ok else "FAIL"
        return ok, f"{status} ({elapsed:.1f}s)\n{tail}", elapsed
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT (>600s)", time.perf_counter() - t0
    except Exception as e:
        return False, f"ERR: {e}", time.perf_counter() - t0


def _run_phase(phase: CorrectionPhase, *, skip_optional: bool) -> dict:
    results: list[dict] = []
    for step in phase.steps:
        if skip_optional and step.optional:
            results.append({"step": step.name, "status": "SKIP", "detail": "optional"})
            continue
        ok, detail, elapsed = _run_step(step)
        status = "PASS" if ok else ("SKIP" if step.optional and not ok else "FAIL")
        if step.optional and not ok:
            status = "SKIP"
        results.append({
            "step": step.name,
            "kind": step.kind,
            "target": step.target,
            "status": status,
            "elapsed": round(elapsed, 2),
            "detail": detail,
        })
        if status == "FAIL":
            print(f"  ✗ {step.name} FAILED")
        else:
            print(f"  ✓ {step.name} {status}")
    fails = sum(1 for r in results if r["status"] == "FAIL")
    return {"phase": phase, "results": results, "fail_count": fails}


def _write_report(phase_results: list[dict], *, duration: float) -> None:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# PHASE-CORRECTION — rapport",
        "",
        f"*Généré {ts} · durée totale {duration:.1f}s*",
        "",
    ]
    total_fail = 0
    for pr in phase_results:
        phase: CorrectionPhase = pr["phase"]
        fails = pr["fail_count"]
        total_fail += fails
        icon = "✅" if fails == 0 else "❌"
        lines.append(f"## {icon} {phase.phase_id} — {phase.title} ({phase.version})")
        lines.append(f"**Agent :** `{phase.agent}` · **Échecs :** {fails}")
        lines.append("")
        lines.append("| Step | Kind | Status | s |")
        lines.append("|------|------|--------|---|")
        for r in pr["results"]:
            lines.append(
                f"| {r['step']} | {r.get('kind', '')} | {r['status']} | {r.get('elapsed', '')} |"
            )
        lines.append("")
        for r in pr["results"]:
            if r["status"] == "FAIL":
                lines.append(f"<details><summary>Échec — {r['step']}</summary>\n\n```\n{r.get('detail', '')}\n```\n</details>\n")
    lines.append("---")
    lines.append(f"**Total échecs : {total_fail}**")
    lines.append("")
    lines.append("Captures : `docs/validation/screenshots/index.html`")
    lines.append("")
    lines.append("Relancer : `python scripts/phase_correction_runner.py --all --screenshots`")
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nRapport → {REPORT}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Orchestrateur phases correction limites")
    ap.add_argument("--phase", default="all", help="phase0..phase5 | all")
    ap.add_argument("--all", action="store_true", help="Alias --phase all")
    ap.add_argument("--screenshots", action="store_true", help="Forcer captures fin phase4")
    ap.add_argument("--skip-optional", action="store_true", help="Ignorer steps optionnels")
    args = ap.parse_args()

    phase_key = "all" if args.all else args.phase
    if phase_key == "all":
        phases = list(CORRECTION_PHASES)
    else:
        p = get_phase(phase_key)
        if not p:
            print(f"Phase inconnue: {phase_key}", file=sys.stderr)
            return 2
        phases = [p]

    if args.screenshots:
        extra = get_phase("phase4")
        if extra and extra not in phases:
            phases = list(phases) + [extra]

    t0 = time.perf_counter()
    all_results: list[dict] = []
    fail_total = 0

    for phase in phases:
        print(f"\n{'='*60}\n  {phase.phase_id.upper()} — {phase.title} [{phase.agent}]\n{'='*60}")
        pr = _run_phase(phase, skip_optional=args.skip_optional)
        all_results.append(pr)
        fail_total += pr["fail_count"]

    _write_report(all_results, duration=time.perf_counter() - t0)
    return 1 if fail_total else 0


if __name__ == "__main__":
    raise SystemExit(main())
