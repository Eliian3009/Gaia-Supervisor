"""
code_review_graph_bridge.py — Local code graph (inventory réel ou pkg optionnel).
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_CRG_BACKEND", "real").lower()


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


def _safe_under_root(path: Path, root: Path) -> Path | None:
    """Resolve path and require it stays under GAIA_BASE."""
    try:
        root_r = root.resolve()
        cand = path if path.is_absolute() else (root_r / path)
        cand_r = cand.resolve()
        if str(cand_r).startswith(str(root_r)):
            return cand_r
    except Exception:
        return None
    return None


def build_or_update(path: str | None = None) -> dict:
    """Build or update structural code graph (inventory réel des .py)."""
    root = _root().resolve()
    if path:
        target = _safe_under_root(Path(path), root)
        if target is None:
            return _err("path hors GAIA_BASE", code="path_denied")
        root = target if target.is_dir() else target.parent
    if _try_real_pkg():
        return _ok(backend="package", note="code-review-graph installed — use CLI/MCP externally", root=str(root))
    py_files = sorted(
        str(p.relative_to(root))
        for p in root.rglob("*.py")
        if "venv" not in p.parts and ".git" not in p.parts
    )[:400]
    return _ok(
        backend="inventory",
        root=str(root),
        nodes=len(py_files),
        sample=py_files[:20],
        note="Inventaire local — install code-review-graph pour graphe AST complet",
    )


def get_impact_radius(files: list | None = None) -> dict:
    """Blast radius of changed files (SIM heuristic by directory)."""
    files = files or []
    impacted = set()
    root = _root().resolve()
    for f in files:
        if not f:
            continue
        safe = _safe_under_root(Path(str(f)), root)
        if safe is None:
            continue
        try:
            rel = str(safe.relative_to(root))
        except ValueError:
            continue
        impacted.add(rel)
        parent = safe.parent
        if parent.exists():
            for sib in parent.glob("*.py"):
                try:
                    impacted.add(str(sib.relative_to(root)))
                except ValueError:
                    pass
    return _ok(
        backend="inventory" if not _try_real_pkg() else "package",
        files=list(files),
        impact=sorted(impacted)[:80],
    )


def get_review_context(files: list | None = None) -> dict:
    """Compact review context for agent."""
    impact = get_impact_radius(files)
    return _ok(
        backend=impact.get("backend", "inventory"),
        summary=f"{len(impact.get('impact', []))} fichiers dans le rayon",
        impact=impact.get("impact", []),
        files=files or [],
    )


def get_minimal_context() -> dict:
    """Ultra-compact context (~100 tokens)."""
    root = _root()
    return _ok(
        backend="inventory",
        hint="Gaia-Opal native OS; modules/ + apps/ + core/",
        root=str(root.name),
    )


def status() -> dict:
    """CRG bridge status."""
    return _ok(backend="package" if _try_real_pkg() else "inventory", module="code_review_graph_bridge")


def info() -> dict:
    return status()
