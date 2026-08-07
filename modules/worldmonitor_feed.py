"""
worldmonitor_feed.py — WorldMonitor-style intel briefs (cache / SIM, no web UI).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

try:
    import gaia_common as gc
except Exception:  # pragma: no cover
    gc = None

_BACKEND = os.environ.get("GAIA_WORLDMONITOR_BACKEND", "real").lower()

_SIM_BRIEFS = {
    "world": "SIM brief: tensions régionales stables; aucun signal critique local Gaia.",
    "tech": "SIM tech: focus agents locaux, graph code, gateways offline.",
    "energy": "SIM energy: cluster RJ45 nominal; budget tokens Autopilot à surveiller.",
}

# Flux réels configurables (NORME: aucune clé en dur).
# Format attendu dans state/worldmonitor_sources.json :
#   {"world": ["https://rss.flash-infos.example/monde.xml"], ...}
_REAL_SOURCES = {
    "world": ["https://feeds.bbci.co.uk/news/world/rss.xml"],
    "tech": ["https://feeds.bbci.co.uk/news/technology/rss.xml"],
    "energy": ["https://feeds.bbci.co.uk/news/business/rss.xml"],
}


def _load_real_sources() -> dict:
    try:
        from core import gaia_common as _gc
        root = Path(_gc.GAIA_BASE)
    except Exception:
        root = Path(os.environ.get("GAIA_BASE", ".")).resolve()
    cfg = root / "state" / "worldmonitor_sources.json"
    if cfg.exists():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return _REAL_SOURCES


def _ok(**data: Any) -> dict:
    if gc and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(msg: str, code: str | None = None) -> dict:
    if gc and hasattr(gc, "err"):
        return gc.err(msg, code=code)
    return {"ok": False, "error": msg, **({"code": code} if code else {})}


def _cache_dir() -> Path:
    if gc and hasattr(gc, "GAIA_BASE"):
        root = Path(gc.GAIA_BASE)
    else:
        root = Path(os.environ.get("GAIA_BASE", ".")).resolve()
    d = root / "data" / "worldmonitor"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _fetch_real(category: str) -> str | None:
    """Récupère un vrai brief depuis les flux RSS configurés.
    Retourne le texte ou None si pas de réseau / lib manquante."""
    try:
        import feedparser
    except Exception:
        return None
    sources = _load_real_sources().get(category) or _REAL_SOURCES.get(category, [])
    if not sources:
        return None
    parts = []
    for url in sources[:3]:
        try:
            d = feedparser.parse(url, agent="Gaia-Opal/1.0")
            for e in (d.entries or [])[:3]:
                title = getattr(e, "title", "")
                summ = getattr(e, "summary", "")
                parts.append(f"- {title}: {summ[:160]}")
        except Exception:
            continue
    return "\n".join(parts) if parts else None


def brief(category: str = "world", country: str | None = None) -> dict:
    """Return an intelligence brief (real RSS if backend=real, else SIM cache)."""
    import re
    raw = (category or "world").lower().strip()
    # Prevent path traversal via category filename.
    if raw not in _SIM_BRIEFS and raw not in _REAL_SOURCES:
        if not re.fullmatch(r"[a-z0-9_-]{1,32}", raw):
            return _err("category invalide", code="bad_args")
        cat = "world"
    else:
        cat = raw

    source_tag = "sim-cache"
    if _BACKEND == "real":
        real = _fetch_real(cat)
        if real:
            text = real
            source_tag = "real-rss"
            backend_used = "real"
        else:
            text = _SIM_BRIEFS.get(cat, _SIM_BRIEFS["world"])
            source_tag = "sim-fallback"
            backend_used = "real-offline"
    else:
        try:
            from core.network_backend_pref import sim_allowed
            if not sim_allowed():
                return _err("backend SIM désactivé — utilise GAIA_WORLDMONITOR_BACKEND=real", code="backend_unavailable")
        except Exception:
            return _err("backend SIM désactivé", code="backend_unavailable")
        text = _SIM_BRIEFS.get(cat, _SIM_BRIEFS["world"])
        backend_used = _BACKEND

    if country:
        text = f"{text} Focus pays={country.upper()}."
    payload = {
        "category": cat,
        "country": country,
        "brief": text,
        "ts": time.time(),
        "backend": backend_used,
        "source": source_tag,
    }
    path = (_cache_dir() / f"{cat}.json").resolve()
    if not str(path).startswith(str(_cache_dir().resolve())):
        return _err("chemin cache invalide", code="path_denied")
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return _ok(**payload)


def list_categories() -> dict:
    """List available brief categories."""
    return _ok(categories=list(_SIM_BRIEFS.keys()), backend=_BACKEND)


def cache_status() -> dict:
    """List cached brief files."""
    files = sorted(p.name for p in _cache_dir().glob("*.json"))
    return _ok(files=files, backend=_BACKEND)


def status() -> dict:
    """WorldMonitor feed status."""
    return _ok(backend=_BACKEND, module="worldmonitor_feed", cached=len(list(_cache_dir().glob('*.json'))))


def info() -> dict:
    return status()
