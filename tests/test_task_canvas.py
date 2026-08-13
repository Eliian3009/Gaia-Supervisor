"""Tests task_canvas — mémoire court terme agent."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401

import gaia_common as gc
from task_canvas import (  # noqa: F401
    TaskCanvasState,
    compress_for_context,
    enabled,
    load_ref,
    record_action,
    to_mermaid,
)


class _FakeAction:
    def __init__(self, name, result, status="success", error=""):
        self.name = name
        self.args = {}
        self.status = type("S", (), {"value": status})()
        self.result = result
        self.error = error
        self.duration_ms = 10


def test_disabled_by_default():
    assert enabled() is False


def test_record_and_mermaid_with_temp_memory(monkeypatch):
    with tempfile.TemporaryDirectory() as td:
        mem = Path(td) / "memory"
        mem.mkdir()
        monkeypatch.setattr(gc, "cfg", lambda k, d=None: {
            "task_canvas_enabled": True,
            "base_memory": str(mem),
            "task_canvas_offload_min_chars": 50,
            "task_canvas_mermaid_max_chars": 4000,
        }.get(k, d))

        big = "x" * 200
        res = record_action("sess1", "Tester OCR", _FakeAction("hf_ocr", {"data": big}))
        assert res.get("ok") is True
        assert res.get("offloaded") is True
        mermaid = res.get("mermaid") or ""
        assert "flowchart TD" in mermaid
        assert "hf_ocr" in mermaid

        cv = compress_for_context("sess1")
        assert cv.get("ok") is True
        assert cv.get("offloaded_count", 0) >= 1

        ref = load_ref("sess1", res["node_id"])
        assert ref.get("ok") is True
        assert "data" in ref.get("content", "")


def test_to_mermaid_empty():
    state = TaskCanvasState(session_id="x", goal="demo")
    m = to_mermaid(state)
    assert "flowchart TD" in m
    assert "demo" in m
