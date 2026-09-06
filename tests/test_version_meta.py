"""Tests métadonnées de version dans les fichiers de données."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def test_version_manifest_matches_version_file():
    manifest = json.loads((ROOT / "VERSION_MANIFEST.json").read_text(encoding="utf-8"))
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    assert manifest["_gaia_meta"]["gaia_version"] == version


def test_defaults_include_gaia_version():
    from core.gaia_common import DEFAULTS, GAIA_VERSION

    assert DEFAULTS["gaia_version"] == GAIA_VERSION
    assert GAIA_VERSION == "1.0_Final"


def test_stamp_and_unwrap_list():
    from core.version_meta import file_version, unwrap_payload, wrap_payload

    wrapped = wrap_payload([{"id": 1}], version="1.0_Final")
    payload, meta = unwrap_payload(wrapped)
    assert payload == [{"id": 1}]
    assert meta["gaia_version"] == "1.0_Final"
    assert file_version(wrapped) == "1.0_Final"


def test_memory_store_roundtrip_versioned(tmp_path, monkeypatch):
    import core.memory_store as ms

    mem_file = tmp_path / "memory.json"
    monkeypatch.setattr(ms, "MEM_FILE", mem_file)
    monkeypatch.setattr(ms, "MEM_DIR", tmp_path)
    ms.remember("test souvenir", category="test")
    raw = json.loads(mem_file.read_text(encoding="utf-8"))
    assert "_gaia_meta" in raw
    assert raw["_gaia_meta"]["gaia_version"] == "1.0_Final"
    items = ms._load_mem()
    assert len(items) == 1
    assert items[0]["text"] == "test souvenir"
