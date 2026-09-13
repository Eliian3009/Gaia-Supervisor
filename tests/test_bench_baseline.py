"""Contrat du baseline FFI (Python / Rust) — schéma JSON, hors réseau offensif."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("GAIA_TEST_MODE", "1")


def _load_script():
    spec = importlib.util.spec_from_file_location(
        "gaia_bench_baseline", ROOT / "scripts" / "bench_baseline.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_measure_schema():
    mod = _load_script()
    row = mod.measure(lambda: None, warmup=1, iters=3)
    assert row["ok"] is True
    for key in (
        "cold_start_ms",
        "steady_state_median_ms",
        "throughput_ops_s",
        "iters",
        "samples_ms",
    ):
        assert key in row
    assert row["iters"] == 3
    assert len(row["samples_ms"]) == 3
    assert row["throughput_ops_s"] >= 0


def test_categories_include_network_and_create_stub():
    mod = _load_script()
    names = {c["id"] for c in mod.CATEGORIES}
    assert "network_scan" in names
    assert "create_stub" in names
    assert "system_telemetry" in names
    assert "network_telemetry" in names
    assert "face_detect" not in names  # vision plus tard


def test_python_baseline_writes_json(tmp_path):
    mod = _load_script()
    out = tmp_path / "baseline_python_ffi.json"
    report = mod.run_backend("python", warmup=0, iters=2, out_path=out)
    assert report["backend"] == "python"
    assert out.is_file()
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["categories"]
    ids = {c["id"] for c in data["categories"]}
    assert "network_scan" in ids
    assert "create_stub" in ids
