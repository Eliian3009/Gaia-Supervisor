"""Tests core.ui_mode."""
from __future__ import annotations

import pytest

from core.ui_mode import MODE_EXPERT, MODE_NOVICE, get_ui_mode, set_ui_mode


def test_set_and_get_ui_mode(monkeypatch, tmp_path):
    cfg_file = tmp_path / "config" / "gaia.json"
    cfg_file.parent.mkdir(parents=True)
    cfg_file.write_text("{}", encoding="utf-8")
    monkeypatch.setattr("core.gaia_common.CONFIG_PATH", cfg_file)
    monkeypatch.setattr("core.gaia_common._runtime_override", {})

    assert set_ui_mode(MODE_NOVICE) == MODE_NOVICE
    assert get_ui_mode() == MODE_NOVICE
    assert set_ui_mode(MODE_EXPERT) == MODE_EXPERT
    assert get_ui_mode() == MODE_EXPERT


def test_invalid_mode_falls_back_to_novice(monkeypatch, tmp_path):
    cfg_file = tmp_path / "config" / "gaia.json"
    cfg_file.parent.mkdir(parents=True)
    cfg_file.write_text('{"ui_mode": "invalid"}', encoding="utf-8")
    monkeypatch.setattr("core.gaia_common.CONFIG_PATH", cfg_file)
    monkeypatch.setattr("core.gaia_common._runtime_override", {})
    assert get_ui_mode() == MODE_NOVICE


def test_env_force_ui_mode(monkeypatch, tmp_path):
    cfg_file = tmp_path / "config" / "gaia.json"
    cfg_file.parent.mkdir(parents=True)
    cfg_file.write_text('{"ui_mode": "expert"}', encoding="utf-8")
    monkeypatch.setattr("core.gaia_common.CONFIG_PATH", cfg_file)
    monkeypatch.setattr("core.gaia_common._runtime_override", {})
    monkeypatch.setenv("GAIA_FORCE_UI_MODE", "novice")
    assert get_ui_mode() == MODE_NOVICE
    monkeypatch.setenv("GAIA_FORCE_UI_MODE", "expert")
    assert get_ui_mode() == MODE_EXPERT
