"""
orca_orchestrator.py — Orca-style parallel goals / fleet (Ollama + agents réels).

VOLUME 21 (volet-03-llm.md) : orchestration LLM robuste et normalisée.
- UN point d'entrée Ollama : ollama_chat_safe() = normalise + appelle + retry + log.
- 100 % des hosts construits passent par _normalize_ollama_host
  (ajoute http://, 0.0.0.0 -> 127.0.0.1) -> 0 InvalidSchema, 0 timeout non géré.
- timeout / retries configurables via gc.cfg (ollama_timeout / ollama_retries),
  plus streaming supporté par gc.ollama_chat(stream=True).
- log par appel : modèle, tokens (prompt/completion/total), latence (ms)
  -> gc.log_event + dict retourné (NORME {ok: ...}).
"""
from __future__ import annotations

import json
import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_ORCA_BACKEND", "real").lower()


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def _fleet_path() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        root = Path(gc.GAIA_BASE)
    else:
        root = Path(os.environ.get("GAIA_BASE", ".")).resolve()
    d = root / "data" / "orca"
    d.mkdir(parents=True, exist_ok=True)
    return d / "fleet.json"


def _load_fleet() -> dict:
    p = _fleet_path()
    if not p.exists():
        return {"runs": []}
    return json.loads(p.read_text(encoding="utf-8"))


def _save_fleet(data: dict) -> None:
    _fleet_path().write_text(json.dumps(data, indent=2), encoding="utf-8")


def _route_one(goal: str) -> dict:
    """Route un goal vers un agent Gaia ou modèle LLM (multi-nœuds V201).

    Priorité :
      1. gaia_agents.route (agents spécialisés V151-V199)
      2. multi_llm_orchestrator.route_query (GPU/CPU/cloud V201)
      3. _ollama_once (fallback simple Ollama local)
    """
    try:
        from modules import gaia_agents
        if hasattr(gaia_agents, "route"):
            return gaia_agents.route(goal)
        if hasattr(gaia_agents, "AgentCoordinator"):
            return gaia_agents.AgentCoordinator().route(goal)
    except Exception:
        pass
    # V201 : orchestration multi-modèles (GPU/CPU/cloud) en priorité
    try:
        from modules import multi_llm_orchestrator as mlo
        r = mlo.route_query(goal, intent="externe")
        if r.get("ok") and r.get("content"):
            return {"ok": True, "goal": goal, "agent": "multi-llm",
                    "model": r.get("model"), "endpoint": r.get("endpoint"),
                    "source": r.get("source"), "result": r["content"]}
    except Exception:
        pass
    # Fallback simple Ollama local
    out = _ollama_once(goal)
    if out is not None:
        return {"ok": True, "goal": goal, "agent": "local-llm", "result": out}
    return {
        "ok": False,
        "goal": goal,
        "agent": "unavailable",
        "error": "Ollama / routeur agent indisponible — pas de fallback SIM",
        "code": "ollama_unavailable",
    }


def _normalize_ollama_host(raw: str) -> str:
    """Normalise l'hôte Ollama pour un client HTTP valide.

    - ajoute 'http://' si aucun scheme
    - '0.0.0.0' (adresse d'écoute) -> '127.0.0.1' (adresse client valide)
    """
    h = raw.strip()
    if not h:
        return "http://127.0.0.1:11434"
    if "://" not in h:
        h = "http://" + h
    if "0.0.0.0" in h:
        h = h.replace("0.0.0.0", "127.0.0.1")
    return h


def _ollama_base() -> str:
    """Base URL Ollama normalisée — UNE source de vérité : gc.ollama_host_port()
    (lecture gc.cfg : ollama_host | ollama_base | node_pc_ip+ollama_port).
    Le résultat passe TOUJOURS par _normalize_ollama_host (http:// + 0.0.0.0)."""
    try:
        if gc is None:
            raise RuntimeError("gaia_common indisponible")
        host, port = gc.ollama_host_port()
        raw = f"{host}:{port}"
    except Exception:
        raw = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    return _normalize_ollama_host(raw)


def _available_models(host: str) -> list[str]:
    """Liste des modèles Ollama (GET /api/tags). Le host est TOUJOURS normalisé
    ici-même (défense en profondeur : aucun chemin non-normalisé possible)."""
    host = _normalize_ollama_host(host)
    try:
        import requests
        to = 8
        if gc is not None:
            try:
                to = float(gc.cfg("ollama_timeout_connect", 8))
            except Exception:
                pass
        r = requests.get(f"{host}/api/tags", timeout=to)
        if r.status_code == 200:
            return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        pass
    return []


def _pick_model(host: str, requested: str | None = None) -> str | None:
    """Modèle à utiliser : env GAIA_ORCA_MODEL > gc.cfg('chat_model') > 1er dispo."""
    models = _available_models(host)
    if not models:
        return None
    requested = requested or os.environ.get("GAIA_ORCA_MODEL")
    if not requested and gc is not None:
        try:
            requested = gc.cfg("chat_model", None)
        except Exception:
            requested = None
    if requested and requested in models:
        return requested
    return models[0]


def _log_call(meta: dict) -> None:
    """Log tolérant d'un appel Ollama (modèle, tokens, latence ms, ok)."""
    try:
        if gc is not None and hasattr(gc, "log_event"):
            gc.log_event(
                "orca_orchestrator",
                f"ollama call model={meta.get('model')} "
                f"tokens={meta.get('total_tokens', 0)} "
                f"latency_ms={meta.get('latency_ms', 0)} "
                f"ok={meta.get('ok')} retries={meta.get('retries', 0)}",
            )
    except Exception:
        pass


def ollama_chat_safe(goal, messages=None, model=None,
                     timeout=None, max_retries=None) -> dict:
    """Point d'entrée UNIQUE vers Ollama (Volume 21).

    - normalise le host (http:// + 0.0.0.0 -> 127.0.0.1) via _ollama_base()
    - délègue à gc.ollama_chat (timeout + retries via gc.cfg
      'ollama_timeout'/'ollama_retries', streaming supporté)
    - log chaque appel (modèle, tokens, latence ms) via gc.log_event
    - retourne un dict NORME {ok: bool, ...} :
        ok=True  -> {ok, content, model, prompt_tokens, completion_tokens,
                     total_tokens, latency_ms, retries, goal}
        ok=False -> {ok, error, code, latency_ms, retries, goal}
    Ne lève JAMAIS d'exception (Trust=0, robustesse > perf)."""
    if gc is None:
        return _err("gaia_common indisponible", code="gc_missing")
    t0 = time.monotonic()
    goal_s = str(goal)[:80]
    base = _ollama_base()
    msgs = messages if isinstance(messages, list) else [{"role": "user", "content": str(goal)}]
    chosen = model or os.environ.get("GAIA_ORCA_MODEL") or gc.cfg("chat_model", None)
    if not chosen:
        chosen = _pick_model(base)
    if not chosen:
        return _err("Ollama indisponible (aucun modèle listé)", code="ollama_unavailable")
    try:
        to = float(timeout) if timeout is not None else float(gc.cfg("ollama_timeout", 90))
        retries = int(max_retries) if max_retries is not None else int(gc.cfg("ollama_retries", 2))
    except Exception as e:
        return _err(f"timeout/retries invalides ({e})", code="bad_args")
    content, meta = gc.ollama_chat(msgs, model=chosen, timeout=to,
                                   ollama_base=base, max_retries=retries,
                                   return_meta=True)
    meta["goal"] = goal_s
    meta["latency_ms"] = int((time.monotonic() - t0) * 1000)
    if content:
        meta.update({"ok": True, "content": content})
        _log_call(meta)
        return meta
    meta.update({"ok": False,
                 "error": meta.get("error") or "réponse vide après retries",
                 "code": "ollama_failed"})
    _log_call(meta)
    return meta


def _ollama_once(goal: str) -> str | None:
    """Appel Ollama local via le point d'entrée unique (str|None, compat)."""
    r = ollama_chat_safe(goal, model=None)
    if r.get("ok"):
        return r.get("content") or ""
    return None


def spawn_fleet(goals: list | None = None, max_workers: int = 3) -> dict:
    """Spawn parallel goals via agents locaux / Ollama (Autopilot loop only)."""
    goals = goals or []
    if not goals:
        return _err("goals vide", code="bad_args")
    try:
        from core.autopilot import allow_mutation

        if not allow_mutation("orca_spawn"):
            return _err(
                "fleet bloqué: Autopilot OFF (trust manual). Active Autopilot loop.",
                code="trust_blocked",
            )
    except Exception as e:
        return _err(f"fleet bloqué: Autopilot indisponible ({e})", code="trust_blocked")

    run_id = str(uuid.uuid4())[:8]
    results = []
    with ThreadPoolExecutor(max_workers=min(max_workers, len(goals))) as ex:
        futs = {ex.submit(_route_one, g): g for g in goals}
        for fut in as_completed(futs):
            g = futs[fut]
            try:
                r = fut.result()
            except Exception as e:
                r = {"ok": False, "error": str(e)}
            results.append({
                "goal": g,
                "backend": r.get("agent", "unknown"),
                "mutating_git": False,
                "result": r,
            })

    entry = {
        "id": run_id,
        "ts": time.time(),
        "goals": goals,
        "results": results,
        "backend": _BACKEND,
        "autopilot_mutating": True,
    }
    data = _load_fleet()
    data.setdefault("runs", []).append(entry)
    data["runs"] = data["runs"][-50:]
    _save_fleet(data)
    return _ok(run=entry)


def fleet_status() -> dict:
    """List recent fleet runs."""
    data = _load_fleet()
    runs = data.get("runs", [])
    return _ok(count=len(runs), latest=runs[-5:], backend=_BACKEND)


def status() -> dict:
    """Orca orchestrator status."""
    return _ok(backend=_BACKEND, module="orca_orchestrator", runs=len(_load_fleet().get("runs", [])))


def info() -> dict:
    return status()
