"""Journal Trust=0 — tentatives reseau locales."""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, List

_lock = threading.Lock()


def _path() -> Path:
    base = os.environ.get("GAIA_BASE")
    root = Path(base) if base else Path(__file__).resolve().parents[1]
    d = root / "state"
    d.mkdir(parents=True, exist_ok=True)
    return d / "trust_journal.jsonl"


def record(kind: str, target: str, *, allowed: bool = False, detail: str = "") -> None:
    entry = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "kind": kind,
        "target": target,
        "allowed": bool(allowed),
        "detail": detail,
        "trust": 0,
    }
    with _lock:
        with _path().open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def list_entries(limit: int = 100) -> List[Dict[str, Any]]:
    p = _path()
    if not p.exists():
        return []
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    out: List[Dict[str, Any]] = []
    for line in lines[-max(1, limit):]:
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            continue
    return list(reversed(out))


def clear() -> None:
    p = _path()
    if p.exists():
        p.unlink()
