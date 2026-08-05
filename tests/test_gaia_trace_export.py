"""Tests export traces Gaia → STS-Format."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401

from gaia_trace_export import (  # noqa: F401
    HARNESS_ID,
    anonymize_text,
    export_cycle_result,
    load_filters,
    write_trace_jsonl,
)


def test_anonymize_redacts_email_and_token():
    raw = "Contact admin@test.com token=abc123secret path D:\\Gaia\\config\\oauth.json"
    out = anonymize_text(raw)
    assert "admin@test.com" not in out
    assert "<EMAIL>" in out
    assert "abc123secret" not in out or "<REDACTED>" in out


def test_export_cycle_sts_format():
    result = {
        "status": "success",
        "goal": "Test export",
        "history": [
            {
                "name": "wifi-force",
                "args": {"ssid": "GaiaNet"},
                "status": "success",
                "result": {"ok": True},
                "duration_ms": 5,
            }
        ],
    }
    lines = export_cycle_result(result, session_id="test_sess")
    assert lines[0]["type"] == "session"
    assert lines[0]["harness"] == HARNESS_ID
    assert lines[0]["id"] == "test_sess"
    assert any(l.get("type") == "message" for l in lines[1:])
    roles = [l["message"]["role"] for l in lines if l.get("type") == "message"]
    assert "user" in roles
    assert "tool" in roles


def test_write_jsonl_roundtrip():
    lines = export_cycle_result({"status": "ok", "goal": "x", "history": []}, session_id="r1")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "trace.jsonl"
        res = write_trace_jsonl(p, lines)
        assert res.get("ok") is True
        parsed = [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
        assert parsed[0]["harness"] == HARNESS_ID


def test_load_filters_has_agenttrove():
    f = load_filters()
    assert "agenttrove" in f
    assert "nl2bash" in f["agenttrove"]["p1_terminal_automation"]
    assert "File-IO" in f["isetrace"]["p1_domains"]
