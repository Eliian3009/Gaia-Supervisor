"""
apps/ — Applications Gaia-OS (user space UI).
- native/ : PyQt6 HUD (app native)
- web/    : FastAPI dashboard (serveur web)
"""
from .registry import build_panel, get_app, list_apps, nav_items

__all__ = ["list_apps", "get_app", "build_panel", "nav_items"]
