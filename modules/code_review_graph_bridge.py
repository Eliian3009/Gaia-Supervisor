"""
code_review_graph_bridge.py — Local code graph (SIM or optional code-review-graph pkg).
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_CRG_BACKEND", "auto").lower()


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def _root() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        return Path(gc.GAIA_BASE)
    return Path(os.environ.get("GAIA_BASE", ".")).resolve()


def _try_real_pkg() -> bool:
    if _BACKEND == "sim":
        return False
    try:
        import code_review_graph  # noqa: F401

        return True
    except Exception:
        return False


def build_or_update(path: str | None = None) -> dict:
    """Build or update structural code graph (SIM inventories .py files)."""
    root = Path(path) if path else _root()
    if _try_real_pkg():
        return _ok(backend="package", note="code-review-graph installed — use CLI/MCP externally", root=str(root))
    py_files = sorted(str(p.relative_to(root)) for p in root.rglob("*.py") if "venv" not in p.parts and ".git" not in p.parts)[:400]
    return _ok(
        backend="sim",
        root=str(root),
        nodes=len(py_files),
        sample=py_files[:20],
        note="SIM inventory — install code-review-graph for full AST graph",
    )


def get_impact_radius(files: list | None = None) -> dict:
    """Blast radius of changed files (SIM heuristic by directory)."""
    files = files or []
    impacted = set(files)
    root = _root()
    for f in files:
        parent = (root / f).parent if f else root
        if parent.exists():
            for sib in parent.glob("*.py"):
                try:
                    impacted.add(str(sib.relative_to(root)))
                except ValueError:
                    impacted.add(str(sib))
    return _ok(backend="sim" if not _try_real_pkg() else "package", files=files, impact=sorted(impacted)[:80])


def get_review_context(files: list | None = None) -> dict:
    """Compact review context for agent."""
    impact = get_impact_radius(files)
    return _ok(
        backend=impact.get("backend", "sim"),
        summary=f"{len(impact.get('impact', []))} fichiers dans le rayon",
        impact=impact.get("impact", []),
        files=files or [],
    )


def get_minimal_context() -> dict:
    """Ultra-compact context (~100 tokens)."""
    root = _root()
    return _ok(
        backend="sim",
        hint="Gaia-Opal native OS; modules/ + apps/ + core/",
        root=str(root.name),
    )


def status() -> dict:
    """CRG bridge status."""
    return _ok(backend="package" if _try_real_pkg() else "sim", module="code_review_graph_bridge")


def info() -> dict:
    return status()
