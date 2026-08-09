"""Tests stack Gaia-OS × HF Spaces."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "modules"))

import bootstrap  # noqa: F401

from hf_spaces_tools import gaia_os_stack, hf_ocr, stack_for_app, status  # noqa: F401


def test_gaia_os_stack_apps():
    from apps.registry import APP_COUNT

    res = gaia_os_stack()
    assert res.get("ok") is True
    apps = res.get("apps") or []
    assert len(apps) == APP_COUNT
    ids = {a["app_id"] for a in apps}
    assert "files" in ids and "mail" in ids and "network" in ids


def test_stack_for_files_has_ocr():
    res = stack_for_app("files")
    assert res.get("ok") is True
    app = res.get("app") or {}
    tools = [h.get("tool") for h in app.get("hf_spaces") or []]
    assert "hf_ocr" in tools


def test_stack_for_dreams_has_omni():
    res = stack_for_app("dreams")
    assert res.get("ok") is True
    app = res.get("app") or {}
    tools = [h.get("tool") for h in app.get("hf_spaces") or []]
    assert "hf_image_edit" in tools
    spaces = [h.get("space") for h in app.get("hf_spaces") or []]
    assert "selfit-camera/Omni-Image-Editor" in spaces


def test_hf_ocr_disabled():
    res = hf_ocr(file_path="/tmp/x.pdf")
    assert res.get("ok") is False
    assert res.get("code") == "hf_spaces_disabled"


def test_status_tools():
    st = status()
    assert "hf_ocr" in (st.get("tools") or [])
