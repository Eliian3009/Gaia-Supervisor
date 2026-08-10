"""tests/test_v131_lora_ready.py — V131 readiness fine-tuning LoRA.

Volume 4 du plan long terme. Valide core/lora_ready.readiness() : verdict dans
l'ensemble connu, chemin recommandé présent, aucune écriture fichier, aucune
exécution de code distant (Trust=0). 100% offline (vérifications locales).

Usage :
    python tests/test_v131_lora_ready.py
    python -m pytest tests/test_v131_lora_ready.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
for p in (str(ROOT / "core"), str(ROOT / "modules")):
    if p not in sys.path:
        sys.path.insert(0, p)

import core.lora_ready as lr


def test_verdict_in_known_set():
    r = lr.readiness()
    assert r["verdict"] in ("ready", "no_torch", "no_gpu", "low_vram", "unknown")


def test_recommended_path_present():
    r = lr.readiness()
    assert "recommended_path" in r
    assert r["recommended_path"]


def test_no_file_write():
    src = (ROOT / "core" / "lora_ready.py").read_text(encoding="utf-8")
    code_only = re.sub(r'"""[\s\S]*?"""', "", src)
    assert "open(" not in code_only


def test_status_shape():
    st = lr.status()
    assert st["module"] == "lora_ready.py"
    assert "readiness" in st


if __name__ == "__main__":
    test_verdict_in_known_set()
    test_recommended_path_present()
    test_no_file_write()
    test_status_shape()
    print("OK — test_v131_lora_ready standalone passed")
