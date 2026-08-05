#!/usr/bin/env python3
"""Boucle benchmark + relecture Gaia-Opal (O-R-A-V).

Enchaîne :
  1. review_loop.py (syntaxe, conventions, tests headless)
  2. bench_features.py (fonctionnel réel)
  3. bench_opal_micro.py (latences)
  4. tests/*.py (régressions)

Produit : BENCHMARK-BOUCLE-latest.md

Usage:
    python scripts/benchmark_loop.py
    python scripts/benchmark_loop.py --quick   # sans bench micro
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "BENCHMARK-BOUCLE-latest.md"
ENV = {
    **dict(__import__("os").environ),
    "PYTHONPATH": f"{ROOT}:{ROOT/'core'}:{ROOT/'modules'}:{ROOT/'kernel'}:{ROOT/'tests'}",
    "GAIA_BASE": str(ROOT),
    "GAIA_AUTOPILOT": "1",
    "GAIA_CRG_BACKEND": "real",
    "GAIA_OPENSHIP_BACKEND": "real",
    "GAIA_RUVIEW_BACKEND": "real",
    "GAIA_WORLDMONITOR_BACKEND": "real",
    "QT_QPA_PLATFORM": "offscreen",
}


def _run(cmd: list[str], timeout: int = 180) -> tuple[int, str]:
    try:
        p = subprocess.run(
            cmd,
            cwd=ROOT,
            capture_output=True, encoding="utf-8", errors="replace",
            text=True,
            timeout=timeout,
            env=ENV,
        )
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode, out
    except Exception as e:
        return 1, str(e)


def _parse_bench_features(out: str) -> dict:
    info = {"pass": 0, "fail": 0, "skip": 0, "total_ms": 0, "fails": []}
    for line in out.splitlines():
        if line.startswith("=== RESULTAT :"):
            # === RESULTAT : 22/26 PASS  (0 FAIL, 4 SKIP)  (1234 ms total) ===
            try:
                part = line.split(":")[1].strip()
                left = part.split("PASS")[0].strip()
                info["pass"], total = left.split("/")
                info["pass"] = int(info["pass"])
                total = int(total)
                if "FAIL" in part:
                    m = re.search(r"\((\d+) FAIL", part)
                    if m:
                        info["fail"] = int(m.group(1))
                    m = re.search(r"(\d+) SKIP", part)
                    if m:
                        info["skip"] = int(m.group(1))
                m = re.search(r"\((\d+) ms total\)", part)
                if m:
                    info["total_ms"] = int(m.group(1))
            except Exception:
                pass
        if line.startswith("FAILS:"):
            info["fails"] = [x.strip() for x in line.replace("FAILS:", "").split(",") if x.strip()]
    return info


def main() -> int:
    parser = argparse.ArgumentParser(description="Boucle benchmark Gaia-Opal")
    parser.add_argument("--quick", action="store_true", help="Sans bench_opal_micro")
    args = parser.parse_args()

    sections: list[str] = []
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    exit_code = 0

    # 1. Review loop
    code, out = _run([sys.executable, "scripts/review_loop.py"])
    sections.append(f"## 1. Relecture (`review_loop.py`)\n\n```\n{out.strip()[-800:]}\n```\n")
    sections.append(f"**Exit:** {code} — voir aussi `REVIEW-BOUCLE-latest.md`\n")
    if code != 0:
        exit_code = 1

    # 2. Bench features
    code, out = _run([sys.executable, "scripts/bench_features.py", "--json", "/tmp/bench_features.json"])
    bench = _parse_bench_features(out)
    sections.append("## 2. Benchmark fonctionnel (`bench_features.py`)\n")
    sections.append(f"- PASS: **{bench.get('pass', '?')}** · FAIL: **{bench.get('fail', '?')}** · SKIP: **{bench.get('skip', '?')}** · ~{bench.get('total_ms', 0)} ms\n")
    if bench.get("fails"):
        sections.append(f"- Échecs : `{', '.join(bench['fails'])}`\n")
    sections.append(f"```\n{out.strip()[-2000:]}\n```\n")
    if code != 0:
        exit_code = 1

    # 3. Bench micro
    if not args.quick:
        code, out = _run([sys.executable, "scripts/bench_opal_micro.py"])
        sections.append("## 3. Micro-benchmark (`bench_opal_micro.py`)\n")
        sections.append(f"**Exit:** {code}\n")
        sections.append(f"```\n{out.strip()[-1500:]}\n```\n")
        if code != 0:
            exit_code = 1

    # 4. Tests
    test_files = [
        "tests/test_network_bt_sim.py",
        "tests/test_opal_plan.py",
        "tests/test_review_fixes.py",
        "tests/test_loop2_regressions.py",
        "tests/test_skills_agent.py",
        "tests/test_skills_jarvis.py",
        "tests/test_gaia_trace_export.py",
        "tests/test_hf_spaces_bridge.py",
        "tests/test_hf_spaces_tools.py",
        "tests/test_task_canvas.py",
        "tests/test_apps_smoke.py",
    ]
    sections.append("## 4. Tests unitaires\n\n| Fichier | Résultat |\n|---------|----------|\n")
    for rel in test_files:
        path = ROOT / rel
        if not path.exists():
            sections.append(f"| `{rel}` | absent |\n")
            continue
        code, out = _run([sys.executable, rel])
        status = "PASS" if code == 0 else "FAIL"
        if code != 0:
            exit_code = 1
        note = ""
        if "SKIP" in out and code == 0:
            status = "SKIP"
        elif "FAIL" in out and code == 0:
            status = "FAIL (partiel)"
            exit_code = 1
        sections.append(f"| `{rel}` | {status} {note} |\n")

    lines = [
        "# Boucle benchmark — Gaia-Opal",
        "",
        f"**Généré :** {now}  ",
        f"**Script :** `scripts/benchmark_loop.py`  ",
        f"**Verdict :** {'✅ OK' if exit_code == 0 else '❌ ÉCHECS'}  ",
        "",
        *sections,
        "",
        "## Prochaine itération",
        "",
        "1. Corriger les FAIL (pas les SKIP PyQt6 sur Linux)",
        "2. `python scripts/benchmark_loop.py`",
        "3. Windows : `Lancer-Tests-GUI.bat` pour valider les 21 panneaux",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Rapport écrit : {REPORT}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
