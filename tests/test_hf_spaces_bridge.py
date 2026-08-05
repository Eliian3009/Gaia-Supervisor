"""Tests pont HF Spaces (squelette v2.0)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401

from hf_spaces_bridge import (  # noqa: F401
    agents_md_url,
    describe_space,
    enabled,
    list_recommended,
    mcp_sse_url,
    status,
)


def test_disabled_by_default():
    assert enabled() is False
    st = status()
    assert st.get("ok") is True
    assert st.get("enabled") is False


def test_urls():
    assert agents_md_url("microsoft/TRELLIS.2").endswith("/spaces/microsoft/TRELLIS.2/agents.md")
    assert "trellis" in mcp_sse_url("microsoft/TRELLIS.2")


def test_list_p1():
    items = list_recommended("p1")
    assert len(items) >= 3
    spaces = {i["space"] for i in items}
    assert "microsoft/TRELLIS.2" in spaces


def test_describe_disabled():
    res = describe_space("baidu/Unlimited-OCR")
    assert res.get("code") == "hf_spaces_disabled"
