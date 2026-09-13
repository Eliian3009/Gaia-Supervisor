"""Providers IA — chemins GAIA_BASE, catalogue ~19, statut Ollama live."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "core"))
    sys.path.insert(0, str(ROOT / "modules"))


def test_supported_providers_count_and_locals():
    from modules.provider_manager import SUPPORTED_PROVIDERS

    assert len(SUPPORTED_PROVIDERS) >= 19
    assert "ollama" in SUPPORTED_PROVIDERS
    assert "lmstudio" in SUPPORTED_PROVIDERS
    assert "openrouter" in SUPPORTED_PROVIDERS
    assert SUPPORTED_PROVIDERS["ollama"]["env_var"] == ""


def test_config_dir_uses_gaia_base(tmp_path, monkeypatch):
    monkeypatch.setenv("GAIA_BASE", str(tmp_path))
    import importlib
    import modules.provider_manager as pm

    importlib.reload(pm)
    cfg = pm.config_dir()
    assert Path(tmp_path) in cfg.resolve().parents or cfg.resolve() == (tmp_path / "config").resolve()
    assert "sangoku" not in str(cfg).lower()
    assert str(cfg).replace("\\", "/").endswith("/config") or cfg.name == "config"


def test_ollama_live_status_contract_offline():
    from modules.provider_manager import ollama_live_status

    with patch("modules.provider_manager._fetch_ollama_tags", side_effect=OSError("down")):
        st = ollama_live_status()
    assert st.get("ok") is True
    assert st.get("online") is False
    assert "models" in st
    assert isinstance(st["models"], list)


def test_ollama_live_status_contract_online():
    from modules.provider_manager import ollama_live_status

    fake = {"models": [{"name": "qwen3:latest"}, {"name": "llama3:8b"}]}
    with patch("modules.provider_manager._fetch_ollama_tags", return_value=fake):
        st = ollama_live_status()
    assert st.get("ok") is True
    assert st.get("online") is True
    assert "qwen3:latest" in st["models"]
    assert st.get("count") == 2


def test_set_key_persists_under_gaia_base(tmp_path, monkeypatch):
    monkeypatch.setenv("GAIA_BASE", str(tmp_path))
    import importlib
    import modules.provider_manager as pm

    importlib.reload(pm)
    mgr = pm.ProviderManager()
    mgr.set_key("groq", "gsk_test_abcd")
    assert mgr.get_key("groq") == "gsk_test_abcd"
    env_file = pm.env_file()
    assert env_file.is_file()
    assert str(tmp_path) in str(env_file.resolve())
    text = env_file.read_text(encoding="utf-8")
    assert "GROQ_API_KEY" in text
