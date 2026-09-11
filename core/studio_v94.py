"""Contrat Studio V94 — Image + 3D + voix + monde Unreal en un flux.

Ne change pas le chrome expert (NavTwoTier sur main). Relie les apps
déjà au registre : creation_hub, imagegen, studio3d, dreams, voice, unreal.
« Monde » = pont Unreal × Hermes, pas WorldMonitor.
"""
from __future__ import annotations

STUDIO_V94_STEPS: tuple[tuple[str, str, str], ...] = (
    ("creation_hub", "Studio", "🎨"),
    ("imagegen", "Images", "🖼"),
    ("studio3d", "3D", "🧊"),
    ("dreams", "Rêves", "💭"),
    ("voice", "Voix", "🔊"),
    ("unreal", "Unreal", "🎮"),
)

STUDIO_V94_APP_IDS: tuple[str, ...] = tuple(step[0] for step in STUDIO_V94_STEPS)

_HUB_TAB_ORDER: tuple[str, ...] = (
    "imagegen",
    "studio3d",
    "voice",
    "unreal",
    "dreams",
)

_ALIASES: dict[str, str] = {
    "photo": "imagegen",
    "image": "imagegen",
    "images": "imagegen",
    "editor": "imagegen",
    "retouche": "imagegen",
    "video": "imagegen",
    "3d": "studio3d",
    "stl": "studio3d",
    "studio3d": "studio3d",
    "voix": "voice",
    "voice": "voice",
    "tts": "voice",
    "music": "voice",
    "unreal": "unreal",
    "world": "unreal",
    "monde": "unreal",
    "player": "unreal",
    "hub": "creation_hub",
    "studio": "creation_hub",
    "creation": "creation_hub",
    "dreams": "dreams",
    "reves": "dreams",
    "rêves": "dreams",
    "rework": "dreams",
}


def resolve_studio_step(detail: str) -> str | None:
    raw = str(detail or "").strip().lower()
    if raw in STUDIO_V94_APP_IDS:
        return raw
    return _ALIASES.get(raw)


def hub_tab_index(detail: str) -> int | None:
    app_id = resolve_studio_step(detail)
    if app_id is None or app_id == "creation_hub":
        return None
    if app_id in _HUB_TAB_ORDER:
        return _HUB_TAB_ORDER.index(app_id)
    return None
