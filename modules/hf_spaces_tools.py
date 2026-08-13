"""Outils Gaia exposant les HF Spaces (cloud opt-in) — complète les apps partielles.

Couche : local d'abord → fallback Space si hf_spaces_enabled + allowlist.
Trust=0 : appels cloud documentés ; confirm_token requis pour uploads (v2.1).

Registre : config/hf_spaces_filters.json → gaia_os_stack
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import gaia_common as gc
except ImportError:  # pragma: no cover
    from core import gaia_common as gc

from hf_spaces_bridge import agents_md_url, describe_space, enabled, fetch_agents_md, mcp_sse_url


def _config() -> Dict[str, Any]:
    root = Path(__file__).resolve().parents[1]
    fp = root / "config" / "hf_spaces_filters.json"
    if not fp.exists():
        return {}
    return json.loads(fp.read_text(encoding="utf-8"))


def _allowlist() -> List[str]:
    cfg_list = gc.cfg("hf_spaces_allowlist")
    if isinstance(cfg_list, list) and cfg_list:
        return [str(x) for x in cfg_list]
    return list(_config().get("default_allowlist") or [])


def _tool_space(tool_name: str) -> Optional[str]:
    bindings = _config().get("tool_bindings") or {}
    return bindings.get(tool_name)


def _check_tool(tool_name: str) -> Dict[str, Any]:
    if not enabled():
        out = gc.err(
            "HF Spaces désactivé — activer hf_spaces_enabled dans gaia.json",
            code="hf_spaces_disabled",
        )
        out["tool"] = tool_name
        return out
    space_id = _tool_space(tool_name)
    if not space_id:
        return gc.err(f"outil HF inconnu: {tool_name}", code="unknown_hf_tool")
    if space_id not in _allowlist():
        out = gc.err(
            f"Space {space_id} hors allowlist — ajouter à hf_spaces_allowlist",
            code="not_allowlisted",
        )
        out.update({"space_id": space_id, "tool": tool_name})
        return out
    return gc.ok(tool=tool_name, space_id=space_id)


def gaia_os_stack() -> Dict[str, Any]:
    """Matrice 21 apps : statut local + Spaces complémentaires."""
    stack = list(_config().get("gaia_os_stack") or [])
    summary = {
        "ok": sum(1 for a in stack if a.get("status") == "ok"),
        "partial": sum(1 for a in stack if a.get("status") == "partial"),
        "sim": sum(1 for a in stack if a.get("status") == "sim"),
        "total": len(stack),
    }
    return gc.ok(
        enabled=enabled(),
        allowlist=_allowlist(),
        summary=summary,
        apps=stack,
        doc="docs/GAIA-OS-SPACES-STACK.md",
    )


def stack_for_app(app_id: str) -> Dict[str, Any]:
    """Détail fonctionnel d'une app."""
    for app in _config().get("gaia_os_stack") or []:
        if app.get("app_id") == app_id:
            out = gc.ok(app=app)
            if app.get("hf_spaces"):
                spaces = []
                for hs in app["hf_spaces"]:
                    sid = hs.get("space")
                    if sid:
                        spaces.append(describe_space(sid))
                out["hf_space_details"] = spaces
            return out
    return gc.err(f"app inconnue: {app_id}", code="unknown_app")


def _route(tool_name: str, **kwargs: Any) -> Dict[str, Any]:
    """Route vers Space — retourne métadonnées d'appel (gradio v2.1)."""
    chk = _check_tool(tool_name)
    if not chk.get("ok"):
        return chk
    space_id = chk["space_id"]
    desc = describe_space(space_id)
    return gc.ok(
        tool=tool_name,
        space_id=space_id,
        phase="route_only",
        agents_md=agents_md_url(space_id),
        mcp_sse=mcp_sse_url(space_id),
        kwargs={k: v for k, v in kwargs.items() if k != "confirm_token"},
        note="Appel Gradio API v2.1 — utiliser agents.md ou Hub MCP",
        **{k: v for k, v in desc.items() if k not in ("ok", "error", "code")},
    )


def hf_ocr(file_path: str = "", **kwargs: Any) -> Dict[str, Any]:
    """OCR PDF/image → texte (app Fichiers · M8)."""
    return _route("hf_ocr", file_path=file_path, **kwargs)


def hf_mesh_3d(image_path: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Image → mesh 3D (app 3D · TRELLIS.2)."""
    return _route("hf_mesh_3d", image_path=image_path, **kwargs)


def hf_scene_describe(image_path: str = "", question: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Description scène / VQA (app Vision · Mage-VL)."""
    return _route("hf_scene_describe", image_path=image_path, question=question, **kwargs)


def hf_transcribe(audio_path: str = "", **kwargs: Any) -> Dict[str, Any]:
    """STT fallback (app Voix)."""
    return _route("hf_transcribe", audio_path=audio_path, **kwargs)


def hf_tts(text: str = "", **kwargs: Any) -> Dict[str, Any]:
    """TTS fallback (app Voix)."""
    return _route("hf_tts", text=text, **kwargs)


def hf_image_gen(prompt: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Génération image cloud (app Rêves)."""
    return _route("hf_image_gen", prompt=prompt, **kwargs)


def hf_image_edit(image_path: str = "", prompt: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Édition image cloud (app Rêves · Omni-Image-Editor)."""
    return _route("hf_image_edit", image_path=image_path, prompt=prompt, **kwargs)


def hf_image_upscale(image_path: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Upscale / watermark removal (app Rêves · Omni-Image-Editor)."""
    return _route("hf_image_upscale", image_path=image_path, **kwargs)


def hf_image_edit_fast(image_path: str = "", prompt: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Édition image rapide fallback (FireRed)."""
    return _route("hf_image_edit_fast", image_path=image_path, prompt=prompt, **kwargs)


def hf_trace_donate(**kwargs: Any) -> Dict[str, Any]:
    """Lien export traces Gaia → trace-commons."""
    chk = _check_tool("hf_trace_donate")
    if not chk.get("ok"):
        return chk
    try:
        from gaia_trace_export import default_export_dir, status as trace_status
    except ImportError:
        return gc.err("gaia_trace_export indisponible", code="import_error")
    ts = trace_status()
    return gc.ok(
        tool="hf_trace_donate",
        space_id=chk["space_id"],
        export_dir=str(default_export_dir()),
        trace_export=ts,
        donate_doc="https://trace-commons-web.hf.space/",
        note="Exporter localement puis PR trace-commons",
    )


def status() -> Dict[str, Any]:
    st = gaia_os_stack()
    return gc.ok(
        enabled=enabled(),
        allowlist_count=len(_allowlist()),
        apps_summary=st.get("summary"),
        tools=list((_config().get("tool_bindings") or {}).keys()),
        phase="v2.0-stack",
    )
