"""
core/observability.py — Observabilité LLM (Volume 30).

Branche le collecteur télémétrie (modules/telemetry.py) sur les appels LLM
sans toucher à core/gaia_common.py : on expose un wrapper `observe_llm`
qui enregistre chaque appel (modèle, tokens, latence, succès) puis délègue
à gc.ollama_chat.

Fournit aussi un rapport agrégé (core/observability.report()) et un export
JSON dans gc.path('telemetry') (jamais en dur).

Normes : FR, zéro chemin en dur (gc.path), subprocess utf-8 errors=replace.
"""
from __future__ import annotations

import time
import threading
from typing import Any, Dict, List, Optional

try:
    from core.gaia_common import cfg, path as gc_path, ollama_chat
except Exception:  # import direct (tests)
    from gaia_common import cfg, path as gc_path, ollama_chat

try:
    from modules.telemetry import get_telemetry, record_llm_call, record_action
    _HAS_TELEMETRY = True
except Exception:
    _HAS_TELEMETRY = False

_lock = threading.Lock()


def _safe_path(name: str) -> str:
    """Résolution de chemin via gc.path (jamais en dur)."""
    try:
        return str(gc_path(name))
    except Exception:
        return name


def observe_llm(messages, model=None, source: str = "llm", **kwargs) -> Any:
    """Wrapper autour de ollama_chat qui enregistre la télémétrie.

    - Latence mesurée (ms).
    - Tokens extraits de meta si return_meta=True.
    - Succès = réponse non vide.
    Retourne le même type que ollama_chat (str ou tuple si return_meta).
    """
    t0 = time.time()
    kwargs.setdefault("return_meta", True)
    try:
        result = ollama_chat(messages, model=model, **kwargs)
    except Exception as e:  # jamais de crash de l'appelant
        dt_ms = int((time.time() - t0) * 1000)
        if _HAS_TELEMETRY:
            record_llm_call(source, model or "", 0, 0, dt_ms, success=False, error=str(e))
        raise

    dt_ms = int((time.time() - t0) * (1000))
    content = result
    tokens_in = tokens_out = 0
    if isinstance(result, tuple):
        content, meta = result
        if isinstance(meta, dict):
            tokens_in = int(meta.get("tokens_prompt", meta.get("tokens_in", 0)) or 0)
            tokens_out = int(meta.get("tokens_completion", meta.get("tokens_out", 0)) or 0)
    success = bool(content) and content != ""
    if _HAS_TELEMETRY:
        record_llm_call(source, model or "", tokens_in, tokens_out, dt_ms, success=success)
    # On rend le même contrat qu'ollama_chat(meta)
    if kwargs.get("return_meta", True):
        return result
    return content


def report() -> Dict[str, Any]:
    """Rapport agrégé des appels LLM (latence moyenne, tokens, succès)."""
    if not _HAS_TELEMETRY:
        return {"observability": "telemetry indisponible", "events": 0}
    tel = get_telemetry()
    events = [e for e in tel._events if e.kind == "llm_call"] if hasattr(tel, "_events") else []
    if not events:
        return {"events": 0, "avg_latency_ms": 0, "total_tokens": 0, "success_rate": 1.0}
    lat = [e.duration_ms for e in events]
    toks = sum((e.tokens_in + e.tokens_out) for e in events)
    ok = sum(1 for e in events if e.success)
    return {
        "events": len(events),
        "avg_latency_ms": sum(lat) // len(lat),
        "max_latency_ms": max(lat),
        "total_tokens": toks,
        "success_rate": ok / len(events),
        "models": sorted({e.model for e in events if e.model}),
    }


def export_json() -> str:
    """Exporte le rapport dans gc.path('telemetry')/report.json."""
    import json
    from pathlib import Path
    out_dir = Path(_safe_path("telemetry"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "report.json"
    data = report()
    try:
        out_file.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                            encoding="utf-8", errors="replace")
    except Exception:
        pass
    return str(out_file)


def get_summary() -> Dict[str, Any]:
    """Point d'entrée pour l'UI / API."""
    return report()


# Intégration transparente : si FastAPI est dispo, branche les endpoints
def mount_endpoints(app) -> None:
    """Ajoute /api/observability/* à l'app FastAPI (si telemetry présent)."""
    if not _HAS_TELEMETRY:
        return
    try:
        from modules.telemetry import get_telemetry_endpoints
        get_telemetry_endpoints(app)
    except Exception:
        pass


if __name__ == "__main__":
    # Test ad-hoc rapide (sans réseau réel : on simule un appel)
    class _Fake:
        def __init__(self):
            self._events = []
    print("observe_llm prêt ; telemetry disponible =", _HAS_TELEMETRY)
    print("report():", report())
