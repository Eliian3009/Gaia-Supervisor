#!/usr/bin/env python3
"""Maj1/inject_maj1.py — Vérification d'injection des 7 modules LLM/RAG/Proxy.

Critère OK : import + info() retourne ok=True et module=<name>.
Deps optionnelles manquantes n'échouent PAS l'injection.
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "core", ROOT / "modules"):
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

MODULES = [
    "vector_store",
    "litellm_pipeline",
    "proxy_manager",
    "instructor_pipeline",
    "outlines_pipeline",
    "dspy_pipeline",
    "crawl4ai_store",
]


def check_one(name: str) -> tuple[bool, str]:
    try:
        mod = importlib.import_module(name)
    except Exception as e:
        return False, f"import fail: {e}"
    info_fn = getattr(mod, "info", None)
    status_fn = getattr(mod, "status", None)
    if not callable(info_fn) or not callable(status_fn):
        return False, "missing info()/status()"
    try:
        meta = info_fn()
        st = status_fn()
    except Exception as e:
        return False, f"info/status error: {e}"
    if not isinstance(meta, dict) or not meta.get("ok"):
        return False, f"info() not ok: {meta}"
    if meta.get("module") != name:
        return False, f"module field mismatch: {meta.get('module')}"
    if not isinstance(st, dict) or "ok" not in st:
        return False, f"status() invalid: {st}"
    avail = meta.get("available", True)
    dep = meta.get("dep", "?")
    return True, f"ok offline={meta.get('offline')} available={avail} dep={dep}"


def main() -> int:
    print("═══ Maj1 injection check ═══")
    print(f"root: {ROOT}")
    ok_n = 0
    for name in MODULES:
        good, detail = check_one(name)
        mark = "OK" if good else "FAIL"
        print(f"  [{mark}] {name} — {detail}")
        if good:
            ok_n += 1
    total = len(MODULES)
    print(f"─── Maj1 injection {ok_n}/{total} {'OK' if ok_n == total else 'FAIL'} ───")
    return 0 if ok_n == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
