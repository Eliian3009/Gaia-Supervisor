"""ui/themes.py — Source UNIQUE des thèmes Gaia-Opal.

Thèmes commutable à chaud. Défaut : **Orange Rouille** (Wasteland).
Norme : aucun autre fichier ne redéfinit THEMES ; tout importe depuis ici.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ui.theme_definitions import THEMES, THEME_NAMES, THEME_DEFAULT
from ui.theme_engine import get_t, set_theme, apply_theme_opal


def resolve_boot_theme(
    cfg_get: Callable[..., Any] | None = None,
    *,
    names: list[str] | None = None,
    default: str | None = None,
) -> str:
    """Thème au démarrage : cfg('ui_theme') puis cfg('theme'), sinon THEME_DEFAULT."""
    known = list(names or THEME_NAMES)
    fallback = default or THEME_DEFAULT
    if fallback not in known:
        fallback = THEME_DEFAULT if THEME_DEFAULT in known else (known[0] if known else "Orange Rouille")
    if cfg_get is None:
        try:
            from core.gaia_common import cfg as cfg_get
        except Exception:
            return fallback
    for key in ("ui_theme", "theme"):
        try:
            raw = cfg_get(key, "")
        except TypeError:
            try:
                raw = cfg_get(key)
            except Exception:
                raw = ""
        except Exception:
            raw = ""
        name = str(raw or "").strip()
        if name in known:
            return name
    return fallback


def persist_ui_theme(name: str) -> str:
    """Écrit ui_theme + theme dans gaia.json (cycle utilisateur)."""
    if name not in THEME_NAMES:
        name = THEME_DEFAULT
    from core.gaia_common import set_cfg

    set_cfg("ui_theme", name)
    set_cfg("theme", name)
    return name


def boot_theme_fingerprint() -> dict[str, Any]:
    """Smoke : thème actif, drapeau wasteland, skin. ok si aligné cfg + wasteland si prévu."""
    from ui.theme_engine import _current_theme_name
    from core.ui_skin import DEFAULT_SKIN, get_ui_skin

    name = str(_current_theme_name or "")
    t = THEMES.get(name, {})
    wasteland = bool(t.get("wasteland") or t.get("leather"))
    active = False
    try:
        from ui.card_qss import wasteland_active

        active = bool(wasteland_active())
    except Exception:
        active = False
    try:
        skin = get_ui_skin()
    except Exception:
        skin = DEFAULT_SKIN
    expected = resolve_boot_theme()
    ok = name == expected and (not wasteland or active)
    return {
        "ok": bool(ok),
        "theme": name,
        "expected": expected,
        "wasteland": wasteland,
        "wasteland_active": active,
        "skin": skin,
        "skin_default": DEFAULT_SKIN,
    }


# Réexport pour compatibilité
__all__ = [
    "THEMES",
    "THEME_NAMES",
    "THEME_DEFAULT",
    "get_t",
    "set_theme",
    "apply_theme_opal",
    "resolve_boot_theme",
    "persist_ui_theme",
    "boot_theme_fingerprint",
]
