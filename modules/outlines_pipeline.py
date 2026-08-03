"""outlines_pipeline.py - Génération contrainte Outlines + Ollama (Maj1).

Trust=0 : offline. Si outlines absent, expose un validateur regex local.
"""
from __future__ import annotations

import re
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    from core import gaia_common as gc


def info() -> dict:
    """Métadonnées outlines_pipeline (injection Maj1)."""
    try:
        import outlines  # noqa: F401
        available = True
        dep = "outlines"
    except Exception:
        available = False
        dep = "outlines (missing)"
    return gc.ok(
        module="outlines_pipeline",
        offline=True,
        dep=dep,
        available=available,
        description="Generation contrainte (Outlines) ou validation regex locale",
    )


def status() -> dict:
    """Disponibilité Outlines."""
    meta = info()
    return gc.ok(available=bool(meta.get("available")), model=gc.cfg("chat_model", "nemotron-nano:9b"))


def constrain(text: str, pattern: str = r"^[\w\s\-]{1,200}$") -> dict:
    """Valide/contraint un texte selon un pattern (fallback sans outlines)."""
    if text is None:
        return gc.err("text requis", code="invalid_args")
    try:
        import outlines  # noqa: F401
        backend = "outlines"
    except Exception:
        backend = "regex_local"
    try:
        rx = re.compile(pattern)
    except re.error as e:
        return gc.err(f"pattern invalide: {e}", code="invalid_pattern")
    ok_match = bool(rx.match(text.strip()))
    if ok_match:
        return gc.ok(backend=backend, matched=True, text=text.strip()[:200], pattern=pattern)
    cleaned = re.sub(r"[^\w\s\-]", "", text).strip()[:200]
    return gc.ok(
        backend=backend,
        matched=bool(rx.match(cleaned)),
        text=cleaned,
        pattern=pattern,
        warning="texte normalise localement",
    )


def generate_choice(prompt: str, choices: list[str]) -> dict:
    """Choisit parmi une liste via Ollama + validation locale."""
    if not choices:
        return gc.err("choices requis", code="invalid_args")
    messages = [
        {"role": "system", "content": f"Reponds par UN seul choix parmi: {', '.join(choices)}"},
        {"role": "user", "content": prompt or "Choisis."},
    ]
    try:
        out = gc.ollama_chat(messages, timeout=45)
        content = ""
        if isinstance(out, dict) and not out.get("error"):
            choices_resp = out.get("choices") or []
            if choices_resp:
                content = (choices_resp[0].get("message") or {}).get("content") or ""
            content = content or str(out.get("response") or "")
        content = (content or "").strip()
        picked = next((c for c in choices if c.lower() in content.lower()), choices[0])
        return gc.ok(choice=picked, raw=content[:200], choices=choices)
    except Exception as e:
        return gc.ok(choice=choices[0], raw="", warning=str(e)[:120], degraded=True)
