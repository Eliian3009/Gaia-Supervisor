"""Compatibilité Qt Style Sheets : rgba() alpha 0–255 (pas 0–1 CSS)."""
from __future__ import annotations

import re

_RGBA_RE = re.compile(
    r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([0-9]*\.?[0-9]+)\s*\)",
    re.IGNORECASE,
)


def qt_alpha(alpha: float | int | str) -> int:
    """Convertit un alpha CSS (0–1) ou déjà Qt (0–255) en entier 0–255."""
    af = float(alpha)
    if af <= 1.0:
        return int(round(max(0.0, min(1.0, af)) * 255))
    return int(round(max(0.0, min(255.0, af))))


def qt_rgba_from_hex(hex_color: str, alpha: float) -> str:
    h = str(hex_color).lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{qt_alpha(alpha)})"


def sanitize_qt_qss(qss: str) -> str:
    """Réécrit tous les rgba(..., a) d'une feuille QSS au format Qt."""

    def _repl(m: re.Match[str]) -> str:
        r, g, b, a = m.groups()
        return f"rgba({int(r)},{int(g)},{int(b)},{qt_alpha(a)})"

    return _RGBA_RE.sub(_repl, qss or "")
