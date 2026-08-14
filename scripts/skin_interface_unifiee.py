#!/usr/bin/env python3
"""Re-export — compat scripts/skin_interface_unifiee.py."""
from core.ui_skin import (  # noqa: F401
    DEFAULT_SKIN,
    SkinVariant,
    get_concept,
    get_recommended,
    get_ui_skin,
    list_concepts,
    set_ui_skin,
)

if __name__ == "__main__":
    from core.ui_skin import list_concepts as _list

    print("=== Skin Variants — Gaia-Opal UI Unifiée ===\n")
    for i, c in enumerate(_list(), 1):
        print(f"{i}. {c.title} ({c.slug})")
        print(f"   {c.tagline}\n")
