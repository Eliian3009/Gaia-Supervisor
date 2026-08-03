"""instructor_pipeline.py - Sorties structurées via Instructor + Ollama (Maj1).

Trust=0 / offline : modèle local uniquement. Si instructor absent → available=False
mais info()/status() restent OK pour l'injection.
"""
from __future__ import annotations

from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    from core import gaia_common as gc


def info() -> dict:
    """Métadonnées instructor_pipeline (injection Maj1)."""
    try:
        import instructor  # noqa: F401
        available = True
        dep = "instructor"
    except Exception:
        available = False
        dep = "instructor (missing)"
    return gc.ok(
        module="instructor_pipeline",
        offline=True,
        ollama_only=True,
        dep=dep,
        available=available,
        description="Extraction structurée (Instructor) sur Ollama local",
    )


def status() -> dict:
    """Disponibilité Instructor + modèle chat."""
    meta = info()
    return gc.ok(
        available=bool(meta.get("available")),
        model=gc.cfg("chat_model", "nemotron-nano:9b"),
        ollama_base=gc.cfg("ollama_base", "http://127.0.0.1:11434"),
    )


def extract_json(prompt: str, schema_hint: str = "object") -> dict:
    """Demande une sortie JSON via ollama_chat (fallback sans instructor)."""
    if not prompt:
        return gc.err("prompt requis", code="invalid_args")
    messages = [
        {
            "role": "system",
            "content": (
                "Tu reponds UNIQUEMENT en JSON valide, sans markdown. "
                f"Schema attendu: {schema_hint}."
            ),
        },
        {"role": "user", "content": prompt},
    ]
    try:
        import instructor  # noqa: F401
        backend = "instructor+ollama"
    except Exception:
        backend = "gaia_common.ollama_chat"

    try:
        out = gc.ollama_chat(messages, timeout=60)
        content = ""
        if isinstance(out, dict):
            if out.get("error"):
                return gc.err(out["error"], code="ollama_error")
            choices = out.get("choices") or []
            if choices:
                content = (choices[0].get("message") or {}).get("content") or ""
            content = content or out.get("response") or out.get("message") or str(out)
        else:
            content = str(out)
        return gc.ok(backend=backend, content=content, schema_hint=schema_hint)
    except Exception as e:
        return gc.err(str(e)[:160], code="instructor_error")
