"""proxy_manager.py - Gestion proxy LOCAL / mesh Gaia (Maj1).

Trust=0 : pas de proxy opaque externe. Configure uniquement le routage
vers ollama_base / mesh_nodes du cluster RJ45.
"""
from __future__ import annotations

import os
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    from core import gaia_common as gc

_STATE: dict[str, Any] = {
    "enabled": False,
    "route": "direct",
    "upstream": None,
}


def info() -> dict:
    """Métadonnées proxy_manager (injection Maj1)."""
    return gc.ok(
        module="proxy_manager",
        offline=True,
        dep="stdlib",
        description="Proxy local mesh/Ollama — aucun proxy cloud Trust=0",
    )


def status() -> dict:
    """État du proxy local."""
    return gc.ok(
        enabled=_STATE["enabled"],
        route=_STATE["route"],
        upstream=_STATE["upstream"] or gc.cfg("ollama_base", "http://127.0.0.1:11434"),
        mesh_nodes=gc.cfg("mesh_nodes", []),
        http_proxy_env=bool(os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy")),
        note="HTTP_PROXY env ignore pour les appels Ollama locaux (Trust=0)",
    )


def configure(route: str = "direct", upstream: str | None = None, enabled: bool = True) -> dict:
    """Configure le routage local (direct → ollama_base, mesh → premier nœud)."""
    route = (route or "direct").strip().lower()
    if route not in ("direct", "mesh"):
        return gc.err("route invalide (direct|mesh)", code="invalid_args")
    if route == "direct":
        upstream = upstream or gc.cfg("ollama_base", "http://127.0.0.1:11434")
    else:
        nodes = gc.cfg("mesh_nodes", []) or ["http://10.0.0.1:11434"]
        upstream = upstream or (nodes[0] if isinstance(nodes, list) and nodes else "http://10.0.0.1:11434")
    _STATE.update({"enabled": bool(enabled), "route": route, "upstream": upstream})
    return gc.ok(**{k: v for k, v in status().items() if k != "ok"})


def resolve_upstream() -> dict:
    """Retourne l'URL upstream effective pour les pipelines LLM."""
    if not _STATE["enabled"]:
        url = gc.cfg("ollama_base", "http://127.0.0.1:11434")
        return gc.ok(upstream=url, route="default")
    return gc.ok(upstream=_STATE["upstream"], route=_STATE["route"])


def route_chat(prompt: str, model: str | None = None, strategy: str = "direct") -> dict:
    """Route un prompt chat via Ollama local / mesh (OmniRoute-local)."""
    if not prompt:
        return gc.err("prompt vide", code="invalid_args")
    strategy = (strategy or "direct").strip().lower()
    if strategy in ("direct", "mesh"):
        configure(route=strategy, enabled=True)
    upstream = resolve_upstream().get("upstream")
    model = model or gc.cfg("chat_model", "qwen2.5:3b")
    try:
        messages = [{"role": "user", "content": prompt}]
        text = gc.ollama_chat(messages, model=model)
        if not (text or "").strip():
            return gc.ok(
                response=f"[SIM omniroute] {prompt[:200]}",
                route="sim",
                upstream=upstream,
                model=model,
                note="Ollama empty — SIM echo",
            )
        return gc.ok(response=text, route=strategy, upstream=upstream, model=model)
    except Exception as e:
        return gc.err(str(e)[:160], code="ollama_fail")
