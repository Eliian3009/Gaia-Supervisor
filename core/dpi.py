"""
dpi.py — Adaptabilité DPI / tactile pour Gaia-Opal (Volume 67).

Fournit un helper léger et offline pour :
  - détecter le DPI/logical DPI (Windows : via ctypes/USER32 GetDpiForSystem,
    fallback 96) et calculer un facteur d'échelle UI.
  - détecter si on est sur un périphérique tactile (Windows : GetSystemMetrics
    SM_DIGITIZER / SM_MAXIMUMTOUCHES), pour activer un mode tactile.
  - exposer des helpers de layout (taille de police, padding) multipliés par le
    facteur d'échelle, sans casser le headless (PyQt6 absent -> valeurs par défaut).

Trust=0 / offline : aucune dépendance réseau ; utilise uniquement des API
système locales (ctypes), graceful si indisponibles (retour valeurs sûres).
Conçu pour être importable headless (py_compile + ad-hoc OK).
"""
from __future__ import annotations

import sys
from typing import Dict, Any


# ---------------------------------------------------------------------------
# DPI (Windows USER32)
# ---------------------------------------------------------------------------
def _detect_dpi_windows() -> int:
    """Retourne le DPI système (ex: 96, 120, 144) ou 96 par défaut."""
    try:
        import ctypes
        try:
            # Windows 10+ : GetDpiForSystem
            dll = ctypes.windll.shcore if hasattr(ctypes, "windll") else None
            if dll and hasattr(dll, "GetDpiForSystem"):
                return int(dll.GetDpiForSystem())
        except Exception:
            pass
        try:
            dll = ctypes.windll.user32 if hasattr(ctypes, "windll") else None
            if dll and hasattr(dll, "GetDeviceCaps"):
                hdc = dll.GetDC(0)
                if hdc:
                    dpi = dll.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
                    dll.ReleaseDC(0, hdc)
                    if dpi:
                        return int(dpi)
        except Exception:
            pass
    except Exception:
        pass
    return 96


def _detect_touch_windows() -> Dict[str, Any]:
    """Renvoie {touch: bool, max_touches: int} via SM_DIGITIZER/SM_MAXIMUMTOUCHES."""
    out = {"touch": False, "max_touches": 0}
    try:
        import ctypes
        dll = ctypes.windll.user32 if hasattr(ctypes, "windll") else None
        if dll and hasattr(dll, "GetSystemMetrics"):
            SM_DIGITIZER = 94
            SM_MAXIMUMTOUCHES = 95
            dig = dll.GetSystemMetrics(SM_DIGITIZER)
            mt = dll.GetSystemMetrics(SM_MAXIMUMTOUCHES)
            out["touch"] = bool(dig & 0x80) if dig else False  # TABLET_CONFIG_RIGHTPAD/INTEGRATED
            out["max_touches"] = int(mt) if mt else 0
    except Exception:
        pass
    return out


_PROFILE_CACHE: Dict[str, Any] | None = None


def get_display_profile() -> Dict[str, Any]:
    """Profil d'affichage (DPI + tactile). Cache process-local."""
    global _PROFILE_CACHE
    if _PROFILE_CACHE is not None:
        return _PROFILE_CACHE
    dpi = _detect_dpi_windows()
    scale = round(dpi / 96.0, 3)
    touch = _detect_touch_windows()
    _PROFILE_CACHE = {
        "dpi": dpi,
        "scale": scale,
        "is_hidpi": dpi > 120,
        "touch": touch["touch"],
        "max_touches": touch["max_touches"],
        "platform": sys.platform,
    }
    return _PROFILE_CACHE


def invalidate_display_profile() -> None:
    """Force la re-détection au prochain appel."""
    global _PROFILE_CACHE
    _PROFILE_CACHE = None


def scaled(value: int, profile: Dict[str, Any] = None) -> int:
    """Multiplie `value` (px) par le facteur d'échelle du profil (ou courant)."""
    if profile is None:
        profile = get_display_profile()
    return int(round(value * profile.get("scale", 1.0)))


def font_size(base: int = 11, profile: Dict[str, Any] = None) -> int:
    """Taille de police recommandée (pt) selon le DPI."""
    return max(8, scaled(base, profile))


def status() -> Dict[str, Any]:
    return {"module": "dpi.py", **get_display_profile()}


if __name__ == "__main__":
    print(get_display_profile())
    print("font 11 ->", font_size(11))
