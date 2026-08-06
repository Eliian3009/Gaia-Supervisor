"""Mode interface Gaia-Opal : novice (chat unique) ou expert (modules)."""
from __future__ import annotations

import os

from core.gaia_common import cfg, set_cfg

MODE_NOVICE = "novice"
MODE_EXPERT = "expert"
VALID_MODES = frozenset({MODE_NOVICE, MODE_EXPERT})


def get_ui_mode() -> str:
    forced = os.environ.get("GAIA_FORCE_UI_MODE", "").strip().lower()
    if forced in VALID_MODES:
        return forced
    mode = str(cfg("ui_mode", MODE_NOVICE) or MODE_NOVICE).strip().lower()
    return mode if mode in VALID_MODES else MODE_NOVICE


def set_ui_mode(mode: str) -> str:
    mode = str(mode or MODE_NOVICE).strip().lower()
    if mode not in VALID_MODES:
        mode = MODE_NOVICE
    set_cfg("ui_mode", mode)
    return mode


def is_novice() -> bool:
    return get_ui_mode() == MODE_NOVICE


def is_expert() -> bool:
    return get_ui_mode() == MODE_EXPERT
