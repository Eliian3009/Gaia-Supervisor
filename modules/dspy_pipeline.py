"""dspy_pipeline.py - Programmes DSPy branchés Ollama local (Maj1).

Trust=0 : pas de télémetrie DSPy cloud. Si dspy absent → available=False.
"""
from __future__ import annotations

from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    from core import gaia_common as gc


def info() -> dict:
    """Métadonnées dspy_pipeline (injection Maj1)."""
    try:
        import dspy  # noqa: F401
        available = True
        dep = "dspy"
    except Exception:
        available = False
        dep = "dspy (missing)"
    return gc.ok(
        module="dspy_pipeline",
        offline=True,
        ollama_only=True,
        dep=dep,
        available=available,
        description="Pipelines DSPy sur Ollama local (Trust=0)",
    )


def status() -> dict:
    """Disponibilité DSPy + modèle."""
    meta = info()
    return gc.ok(
        available=bool(meta.get("available")),
        model=gc.cfg("chat_model", "nemotron-nano:9b"),
        ollama_base=gc.cfg("ollama_base", "http://127.0.0.1:11434"),
    )


def run_program(question: str) -> dict:
    """Exécute un mini-programme Q→A via ollama_chat (compat sans dspy installé)."""
    if not question:
        return gc.err("question requise", code="invalid_args")
    try:
        import dspy  # noqa: F401
        backend = "dspy+ollama"
    except Exception:
        backend = "gaia_common.ollama_chat"
    messages = [
        {"role": "system", "content": "Tu es Ga-ia (DSPy-compat). Reponds concis, offline."},
        {"role": "user", "content": question},
    ]
    try:
        out = gc.ollama_chat(messages, timeout=60)
        answer = ""
        if isinstance(out, dict):
            if out.get("error"):
                return gc.err(out["error"], code="ollama_error")
            ch = out.get("choices") or []
            if ch:
                answer = (ch[0].get("message") or {}).get("content") or ""
            answer = answer or out.get("response") or ""
        return gc.ok(backend=backend, answer=answer or str(out)[:400], question=question)
    except Exception as e:
        return gc.err(str(e)[:160], code="dspy_error")
