#!/usr/bin/env python3
"""Benchmark des modèles Gaia (qualité + débit).

Enchaîne :
  1. bench_quant (latence / tok/s / VRAM) — Volume 24
  2. eval_models (30 questions fixes) — Volume 28

Usage :
  GAIA_BASE=. PYTHONPATH=. python3 scripts/run_model_benchmark.py
  GAIA_BASE=. python3 scripts/run_model_benchmark.py --models qwen3:8b qwen3:14b
  GAIA_BASE=. python3 scripts/run_model_benchmark.py --quick   # 6 questions, timeout 120s
  GAIA_BASE=. python3 scripts/run_model_benchmark.py --json logs/benchmark_run.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("GAIA_BASE", str(ROOT))

from core.eval_models import QUESTIONS_BANK, run_benchmark  # noqa: E402

_BENCH_QUANT = ROOT / "scripts" / "bench" / "bench_quant.py"
import importlib.util

_spec = importlib.util.spec_from_file_location("bench_quant", _BENCH_QUANT)
_bq = importlib.util.module_from_spec(_spec)
assert _spec and _spec.loader
_spec.loader.exec_module(_bq)
construire_rapport = _bq.construire_rapport


QUICK_IDS = ("code_01", "code_02", "log_01", "log_02", "fr_01", "fr_02")

DEFAULT_MODELS = ("qwen2.5:3b", "qwen3:8b", "qwen3:14b")


def _models_from_config() -> list[str]:
    from core.gaia_common import cfg

    seen: set[str] = set()
    out: list[str] = []
    for key in ("chat_model", "fast_model", "code_model", "vision_model"):
        mid = str(cfg(key, "") or "").strip()
        if mid and mid not in seen:
            seen.add(mid)
            out.append(mid)
    return out or list(DEFAULT_MODELS)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Benchmark modèles Gaia (quant + eval)")
    ap.add_argument("--models", nargs="*", help="modèles Ollama (défaut : profils gaia.json)")
    ap.add_argument("--quick", action="store_true", help="6 questions + timeout 120s (CPU)")
    ap.add_argument("--runs", type=int, default=2, help="itérations bench_quant")
    ap.add_argument("--json", dest="json_out", default=None, help="export rapport consolidé")
    args = ap.parse_args(argv)

    models = args.models or _models_from_config()
    questions = [q for q in QUESTIONS_BANK if q["id"] in QUICK_IDS] if args.quick else None

    if args.quick:
        os.environ["eval_q_timeout"] = "120"

    quant_reports = []
    for mid in models:
        quant_reports.append(construire_rapport(mid, args.runs, mesurer=True))

    eval_report = run_benchmark(models, questions=questions)

    consolidated = {
        "genere_le": datetime.now(timezone.utc).isoformat(),
        "environnement": {
            "gaia_base": os.environ.get("GAIA_BASE", str(ROOT)),
            "quick": args.quick,
            "n_questions": len(questions) if questions else len(QUESTIONS_BANK),
        },
        "modeles_cibles": models,
        "bench_quant": quant_reports,
        "eval_models": {
            "rapport_path": eval_report.get("rapport_path"),
            "rapport_path_latest": eval_report.get("rapport_path_latest"),
            "score_moyen_global": eval_report.get("score_moyen_global"),
            "resume": [
                {
                    "model": m["model"],
                    "score_moyen": m.get("score_moyen"),
                    "latence_moyenne_ms": m.get("latence_moyenne_ms"),
                    "score_par_categorie": m.get("score_par_categorie"),
                }
                for m in eval_report.get("modeles", [])
            ],
        },
    }

    print(json.dumps(consolidated["eval_models"], ensure_ascii=False, indent=2))

    if args.json_out:
        dest = Path(args.json_out)
        if not dest.is_absolute():
            from core.gaia_common import path as gaia_path

            dest = gaia_path("logs") / dest
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(consolidated, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Rapport consolidé : {dest}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
