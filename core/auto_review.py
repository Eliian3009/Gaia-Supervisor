"""core/auto_review.py — V169 : code auto-revu.

Intègre la revue de code automatique au flux de dev : à chaque push/commit,
les fichiers Python MODIFIÉS sont revus (modules/code_reviewer) et un rapport
structuré est produit — sans bloquer le push (la revue est un garde-fou
informatif, pas un blocage : le blocage reste V141).

  - review_changed()     : revue des fichiers modifiés depuis le dernier tag
  - review_files(paths)  : revue d'une liste explicite de fichiers
  - summary(report)      : résumé court (findings P0/P1)

Garde-fous (Trust=0) :
  - La revue n'APPLIQUE JAMAIS de code (apply reste un choix explicite).
  - Un fichier illisible / trop gros est signalé, pas crashé.
  - Ollama absent -> rapport « revue indisponible », zéro blocage.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent


def _git_changed_since(tag: str = "v2.0.0-opal") -> List[Path]:
    """Fichiers .py modifiés depuis un tag (ou HEAD~10 en fallback)."""
    try:
        out = subprocess.run(
            ["git", "diff", "--name-only", tag, "HEAD"], capture_output=True,
            text=True, cwd=str(ROOT), timeout=30).stdout
    except Exception:
        out = ""
    if not out.strip():
        try:
            out = subprocess.run(
                ["git", "diff", "--name-only", "HEAD~10", "HEAD"],
                capture_output=True, text=True, cwd=str(ROOT), timeout=30).stdout
        except Exception:
            out = ""
    return [ROOT / f for f in out.splitlines()
            if f.endswith(".py") and (ROOT / f).is_file()]


def review_files(paths: List[Path], model: Optional[str] = None,
                 max_lines: int = 2000) -> Dict[str, Any]:
    """Revue d'une liste de fichiers via modules/code_reviewer (Ollama)."""
    import sys
    sys.path.insert(0, str(ROOT))
    # précharge le package kernel AVANT code_reviewer (qui insère kernel/ dans
    # sys.path et shadowe le package par un module top-level -> import relatif cassé)
    try:
        import kernel.tool  # noqa: F401
    except Exception:
        pass
    from modules import code_reviewer as cr
    reviewed, skipped = [], []
    for p in paths:
        try:
            if not p.is_file():
                skipped.append({"file": str(p), "reason": "introuvable"})
                continue
            if p.stat().st_size > 200_000:
                skipped.append({"file": str(p), "reason": "trop gros"})
                continue
            r = cr.review_file(str(p), model=model, max_lines=max_lines)
            reviewed.append({"file": str(p), **r})
        except Exception as exc:
            skipped.append({"file": str(p), "reason": str(exc)[:120]})
    return {"ok": True, "reviewed": reviewed, "skipped": skipped,
            "count": len(reviewed)}


def review_changed(tag: str = "v2.0.0-opal",
                   model: Optional[str] = None) -> Dict[str, Any]:
    """Revue des fichiers modifiés depuis le dernier tag (auto-revue)."""
    paths = _git_changed_since(tag)
    if not paths:
        return {"ok": True, "count": 0, "reviewed": [], "skipped": [],
                "message": "aucun fichier .py modifié"}
    return review_files(paths, model=model)


def summary(report: Dict[str, Any]) -> Dict[str, Any]:
    """Résumé des findings : P0 (sévères) et P1 (mineurs) par fichier."""
    p0, p1 = [], []
    for r in report.get("reviewed", []):
        f = r.get("file", "?")
        for finding in (r.get("findings") or r.get("issues") or []):
            sev = str(finding.get("severity", finding.get("level", ""))).lower()
            line = finding.get("line", finding.get("ligne", "?"))
            label = finding.get("rule", finding.get("check", finding.get("message", "")))
            entry = {"file": f, "line": line, "label": str(label)[:90]}
            if sev in ("p0", "severe", "critique", "high", "error"):
                p0.append(entry)
            elif sev in ("p1", "warn", "warning", "mineur", "medium"):
                p1.append(entry)
    return {"ok": True, "p0": p0, "p1": p1,
            "count_p0": len(p0), "count_p1": len(p1),
            "skipped": report.get("skipped", [])}


def status() -> Dict[str, Any]:
    return {"module": "auto_review.py",
            "root": str(ROOT),
            "reviewer": "modules/code_reviewer.py (Ollama local)",
            "blocage": "non — revue informative (V141 reste le bloqueur)"}


if __name__ == "__main__":
    print(json.dumps(status(), indent=2, ensure_ascii=False, default=str))
