"""Concept UI unifiée — persistance des 5 dispositions Gaia-Opal."""
from __future__ import annotations

import os

from core.gaia_common import cfg, set_cfg

CONCEPT_CHAT_FIRST = "chat-first"
CONCEPT_HUB_TILES = "hub-tuiles"
CONCEPT_RAIL = "rail-contextuel"
CONCEPT_TABS_SEARCH = "onglets-recherche"
CONCEPT_FLUX = "flux-unique"

CONCEPT_SLUGS: tuple[str, ...] = (
    CONCEPT_CHAT_FIRST,
    CONCEPT_HUB_TILES,
    CONCEPT_RAIL,
    CONCEPT_TABS_SEARCH,
    CONCEPT_FLUX,
)

CONCEPT_DEFAULT = CONCEPT_RAIL


def get_ui_concept() -> str:
    forced = os.environ.get("GAIA_UI_CONCEPT", "").strip()
    if forced in CONCEPT_SLUGS:
        return forced
    slug = str(cfg("ui_concept", CONCEPT_DEFAULT) or CONCEPT_DEFAULT).strip()
    return slug if slug in CONCEPT_SLUGS else CONCEPT_DEFAULT


def set_ui_concept(slug: str) -> str:
    slug = str(slug or CONCEPT_DEFAULT).strip()
    if slug not in CONCEPT_SLUGS:
        slug = CONCEPT_DEFAULT
    set_cfg("ui_concept", slug)
    return slug
