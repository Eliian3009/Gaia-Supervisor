"""litellm_pipeline.py - Pipeline LiteLLM ROUTÉ Ollama local (Maj1).

Trust=0 : aucun provider cloud. Base URL = ollama_base (PC Puissance).
Si litellm absent → dep_missing (module reste injectable).
"""
from __future__ import annotations

from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    from core import gaia_common as gc


def info() -> dict:
    """Métadonnées litellm_pipeline (injection Maj1)."""
    try:
        import litellm  # noqa: F401
        dep = "litellm"
        available = True
    except Exception:
        dep = "litellm (missing)"
        available = False
    return gc.ok(
        module="litellm_pipeline",
        offline=True,
        ollama_only=True,
        dep=dep,
        available=available,
        description="Chat completions via LiteLLM → Ollama local uniquement",
    )


def status() -> dict:
    """Vérifie disponibilité LiteLLM + ollama_base."""
    meta = info()
    return gc.ok(
        available=bool(meta.get("available")),
        ollama_base=gc.cfg("ollama_base", "http://127.0.0.1:11434"),
        model=gc.cfg("chat_model", "nemotron-nano:9b"),
    )


def chat(messages: list[dict], model: str | None = None, **kwargs: Any) -> dict:
    """Appel chat local. Préfère gaia_common.ollama_chat ; LiteLLM si présent."""
    if not messages:
        return gc.err("messages requis", code="invalid_args")
    model = model or gc.cfg("chat_model", "nemotron-nano:9b")
    base = gc.cfg("ollama_base", "http://127.0.0.1:11434")

    try:
        out = gc.ollama_chat(messages, model=model, ollama_base=base, timeout=kwargs.get("timeout", 60))
        if isinstance(out, dict) and out.get("error"):
            return gc.err(out["error"], code="ollama_error")
        return gc.ok(backend="gaia_common.ollama_chat", model=model, result=out)
    except Exception as e:
        try:
            import litellm
            litellm.drop_params = True
            resp = litellm.completion(
                model=f"ollama/{model}",
                messages=messages,
                api_base=base,
                timeout=kwargs.get("timeout", 60),
            )
            content = resp.choices[0].message.content if resp and resp.choices else ""
            return gc.ok(backend="litellm.ollama", model=model, content=content)
        except ImportError:
            return gc.err(f"ollama indisponible: {e}", code="dep_missing")
        except Exception as e2:
            return gc.err(str(e2)[:160], code="litellm_error")
