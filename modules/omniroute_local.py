"""
omniroute_local.py — OmniRoute-style local LLM gateway (Ollama + RJ45 mesh only).
"""
from __future__ import annotations

import os
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def list_routes() -> dict:
    """List offline routes (no cloud providers)."""
    routes = [
        {"id": "ollama-direct", "target": "local Ollama", "priority": 1},
        {"id": "mesh-puissance", "target": "10.0.0.1 Ollama", "priority": 2},
        {"id": "mesh-minipc", "target": "10.0.0.2 Ollama", "priority": 3},
    ]
    return _ok(routes=routes, cloud_providers=0)


def route(prompt: str = "", model: str | None = None, strategy: str = "direct") -> dict:
    """Route a chat prompt via proxy_manager / gaia_common (offline)."""
    if not prompt:
        return _err("prompt vide", code="bad_args")
    model = model or (gc.cfg("chat_model") if gc and hasattr(gc, "cfg") else "qwen2.5:3b")
    try:
        from modules import proxy_manager

        if hasattr(proxy_manager, "route_chat"):
            res = proxy_manager.route_chat(prompt, model=model, strategy=strategy)
            if isinstance(res, dict) and res.get("ok") and (res.get("response") or "").strip():
                return res
            if isinstance(res, dict) and res.get("ok") and res.get("route") == "sim":
                return res
        if hasattr(proxy_manager, "chat"):
            res = proxy_manager.chat(prompt, model=model)
            if isinstance(res, dict) and res.get("ok") and (res.get("response") or "").strip():
                return res
    except Exception:
        pass
    # Fallback direct Ollama
    if gc and hasattr(gc, "ollama_chat"):
        try:
            text = gc.ollama_chat([{"role": "user", "content": prompt}], model=model)
            if (text or "").strip():
                return _ok(response=text, route="ollama-direct", model=model, strategy=strategy)
        except Exception as e:
            return _err(str(e), code="ollama_fail")
    return _ok(
        response=f"[SIM omniroute] {prompt[:200]}",
        route="sim",
        model=model,
        strategy=strategy,
        note="Ollama unavailable — SIM echo",
    )


def health() -> dict:
    """Gateway health (local only)."""
    base = gc.cfg("ollama_base", "http://127.0.0.1:11434") if gc and hasattr(gc, "cfg") else "http://127.0.0.1:11434"
    return _ok(ollama_base=base, cloud=False, module="omniroute_local")


def status() -> dict:
    return health()


def info() -> dict:
    return health()
