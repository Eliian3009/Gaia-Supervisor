"""Icônes SVG vectorielles pour les 5 concepts d'interface."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PyQt6.QtCore import QByteArray, QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

_ICON_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons" / "skin"

_SLUGS = frozenset(
    {
        "chat-first",
        "hub-tuiles",
        "rail-contextuel",
        "onglets-recherche",
        "flux-unique",
    }
)


def has_skin_icon(slug: str) -> bool:
    return slug in _SLUGS and (_ICON_DIR / f"{slug}.svg").is_file()


@lru_cache(maxsize=64)
def _svg_bytes(slug: str, color: str) -> bytes:
    path = _ICON_DIR / f"{slug}.svg"
    if not path.is_file():
        return b""
    raw = path.read_text(encoding="utf-8").replace("currentColor", color)
    return raw.encode("utf-8")


def render_skin_pixmap(
    slug: str,
    accent: str,
    size: int = 28,
    *,
    filled: bool = False,
    on_accent: str = "#1a1614",
) -> QPixmap:
    """Rend l'icône SVG en pixmap (couleur accent dynamique)."""
    color = on_accent if filled else accent
    data = _svg_bytes(slug, color)
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    if not data:
        return pm
    renderer = QSvgRenderer(QByteArray(data))
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    renderer.render(painter)
    painter.end()
    return pm


def skin_icon(
    slug: str,
    accent: str,
    size: int = 28,
    *,
    filled: bool = False,
    on_accent: str = "#1a1614",
) -> QIcon:
    pm = render_skin_pixmap(slug, accent, size, filled=filled, on_accent=on_accent)
    icon = QIcon()
    icon.addPixmap(pm, QIcon.Mode.Normal, QIcon.State.Off)
    if filled:
        icon.addPixmap(pm, QIcon.Mode.Normal, QIcon.State.On)
    return icon
