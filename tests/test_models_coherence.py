"""Cohérence config modèles (norme 33dbaa8)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "core"))


def test_chat_model_default_aligned():
    from core.gaia_common import CHAT_MODEL_DEFAULT, DEFAULTS, cfg

    assert CHAT_MODEL_DEFAULT == DEFAULTS["chat_model"]
    assert cfg("chat_model", CHAT_MODEL_DEFAULT) == CHAT_MODEL_DEFAULT


def test_ollama_host_port_parses_combined():
    from core.gaia_common import ollama_host_port, set_cfg

    set_cfg("ollama_host", "127.0.0.1:11434")
    host, port = ollama_host_port()
    assert host == "127.0.0.1"
    assert port == 11434


def test_models_config_fallback_uses_chat_model():
    from core.gaia_common import CHAT_MODEL_DEFAULT
    from core.models_config import default_model

    assert default_model(online=False) == CHAT_MODEL_DEFAULT


def test_kernel_gaia_on_init_uses_chat_model_not_ollama_model(monkeypatch):
    from kernel.gaia import GaiaAgent

    agent = GaiaAgent()
    agent.on_init()
    assert agent._model
    assert ":" not in str(agent._ollama_host) or agent._ollama_host.count(":") == 0
    assert 1 <= int(agent._ollama_port) <= 65535
