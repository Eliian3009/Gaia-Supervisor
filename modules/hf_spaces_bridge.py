"""Pont optionnel vers Hugging Face Spaces (agents.md / MCP SSE).

Squelette v2.0 — **désactivé par défaut** (`hf_spaces_enabled: false`).
Gaia reste offline-first ; les Spaces sont des backends cloud opt-in (Puissance + HF_TOKEN).

Spec agents.md : https://huggingface.co/docs/hub/spaces-agents
Filtres : config/hf_spaces_filters.json
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import quote

try:
    import gaia_common as gc
except ImportError:  # pragma: no cover
    from core import gaia_common as gc

_SPACE_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def enabled() -> bool:
    return bool(gc.cfg("hf_spaces_enabled", False))


def _filters() -> Dict[str, Any]:
    root = Path(__file__).resolve().parents[1]
    fp = root / "config" / "hf_spaces_filters.json"
    if not fp.exists():
        return {}
    return json.loads(fp.read_text(encoding="utf-8"))


def _normalize_space_id(space_id: str) -> str:
    s = (space_id or "").strip()
    if not _SPACE_RE.match(s):
        raise ValueError(f"space_id invalide: {space_id!r}")
    return s


def agents_md_url(space_id: str) -> str:
    """URL agents.md d'un Space Gradio."""
    sid = _normalize_space_id(space_id)
    return f"https://huggingface.co/spaces/{sid}/agents.md"


def mcp_sse_url(space_id: str) -> str:
    """URL MCP SSE typique d'un Space (convention HF)."""
    sid = _normalize_space_id(space_id)
    user, name = sid.split("/", 1)
    slug = f"{user}-{name}".lower().replace("_", "-")
    return f"https://{slug}.hf.space/gradio_api/mcp/sse"


def list_recommended(priority: str = "p1") -> List[Dict[str, Any]]:
    """Liste les Spaces filtrés pour Gaia."""
    f = _filters()
    key = {
        "p1": "p1_gaia_apps",
        "p2": "p2_agent_patterns",
        "p3": "p3_cloud_opt_in",
    }.get(priority.lower(), "p1_gaia_apps")
    return list(f.get(key) or [])


def describe_space(space_id: str) -> Dict[str, Any]:
    """Métadonnées locales + URLs d'appel (sans requête réseau si disabled)."""
    sid = _normalize_space_id(space_id)
    meta = {
        "space_id": sid,
        "agents_md": agents_md_url(sid),
        "mcp_sse": mcp_sse_url(sid),
    }
    if not enabled():
        out = gc.err("HF Spaces désactivé — hf_spaces_enabled dans gaia.json", code="hf_spaces_disabled")
        out.update(meta)
        return out
    return gc.ok(**meta, note="Fetch agents.md via fetch_agents_md() — requiert réseau + HF_TOKEN")


def fetch_agents_md(space_id: str, *, timeout: float = 15.0) -> Dict[str, Any]:
    """Télécharge agents.md (opt-in cloud)."""
    if not enabled():
        return gc.err("HF Spaces désactivé", code="hf_spaces_disabled")
    sid = _normalize_space_id(space_id)
    url = agents_md_url(sid)
    token = gc.cfg("hf_token") or gc.cfg("HF_TOKEN")
    if not token:
        import os
        token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
    headers = {"User-Agent": "Gaia-Opal/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        import urllib.request

        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        return gc.ok(space_id=sid, url=url, agents_md=body[:50000])
    except Exception as e:
        out = gc.err(f"fetch agents.md: {e}", code="fetch_failed")
        out.update({"space_id": sid, "url": url})
        return out


def call_space_stub(space_id: str, endpoint: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Placeholder — implémentation v2.1 : parser agents.md + gradio_api/call."""
    if not enabled():
        return gc.err("HF Spaces désactivé", code="hf_spaces_disabled")
    return gc.err(
        "Appel Space non implémenté — utiliser agents.md manuellement ou MCP client",
        code="not_implemented",
    )


def status() -> Dict[str, Any]:
    f = _filters()
    return gc.ok(
        enabled=enabled(),
        phase="v2.0-skeleton",
        p1_count=len(f.get("p1_gaia_apps") or []),
        filters_config="config/hf_spaces_filters.json",
        doc="docs/HF-SPACES-AGENTS.md",
        mcp_settings="https://huggingface.co/settings/mcp",
    )
