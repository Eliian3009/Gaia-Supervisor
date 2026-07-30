"""apps/ — Applications Gaia-OS (user space UI sous Gaia-Opal).

Ga-ia-OS est le hub central : chaque app combine des outils du ToolRegistry.
"""
from .registry import list_apps, get_app, build_panel, nav_items

__all__ = ["list_apps", "get_app", "build_panel", "nav_items"]
