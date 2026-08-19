"""Shared sculpted-surface declarations and contained painter effects."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen


_SURFACE_LEVELS = {"shell", "section", "inset", "control"}


def _rgba(color: str, alpha: float) -> str:
    value = color.lstrip("#")
    if len(value) == 3:
        value = "".join(part * 2 for part in value)
    red, green, blue = int(value[:2], 16), int(value[2:4], 16), int(value[4:6], 16)
    return f"rgba({red}, {green}, {blue}, {alpha})"


def surface_qss(t: dict, level: str, radius_px: int) -> str:
    """Return theme-token QSS for a raised shell or recessed surface."""
    if level not in _SURFACE_LEVELS:
        raise ValueError(f"Unknown surface level: {level}")
    if level == "shell":
        background = t["panel"]
        top = _rgba(t["accent2"], 0.24)
        bottom = _rgba(t["line"], 0.90)
    elif level == "section":
        background = t["panel2"]
        top = _rgba(t["accent"], 0.34)
        bottom = _rgba(t["line"], 0.96)
    elif level == "inset":
        background = t["panel"]
        top = _rgba(t["line"], 0.58)
        bottom = _rgba(t["accent"], 0.16)
    else:
        background = t["panel2"]
        top = _rgba(t["accent2"], 0.28)
        bottom = _rgba(t["line"], 0.92)
    side = _rgba(t["line"], 0.72)
    return (
        f"background: {background}; "
        f"border-top: 1px solid {top}; "
        f"border-bottom: 1px solid {bottom}; "
        f"border-left: 1px solid {side}; border-right: 1px solid {side}; "
        f"border-radius: {radius_px}px;"
    )


def section_spacing_qss(t: dict) -> str:
    """Shared divider and spacing treatment for module header/body pairs."""
    return (
        f"QFrame#module_header {{ border-bottom: 1px solid {_rgba(t['accent'], 0.24)}; }} "
        f"QFrame#module_body_wrap {{ margin-top: 8px; }}"
    )


def paint_sculpted_surface(
    painter: QPainter,
    shape: QPainterPath,
    bounds: QRectF,
    accent: QColor,
    level: str,
    active: bool,
    clip_rect: QRectF | None = None,
) -> None:
    """Paint a top-lit, lower-relief contour without escaping its bounds."""
    if level not in _SURFACE_LEVELS:
        raise ValueError(f"Unknown surface level: {level}")
    painter.save()
    if clip_rect is not None:
        painter.setClipRect(clip_rect)
    painter.setClipPath(shape, Qt.ClipOperation.IntersectClip)

    lower = QColor(accent.darker(190))
    lower.setAlpha(84 if active else 56)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(lower)
    painter.save()
    painter.translate(0, 1.5 if active else 2.2)
    painter.drawPath(shape)
    painter.restore()

    top = QColor(accent.lighter(135))
    top.setAlpha(116 if active else 64)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(top, 1.0))
    painter.drawPath(shape)

    if active:
        halo = QColor(accent)
        halo.setAlpha(28)
        painter.setPen(QPen(halo, 2.0))
        painter.drawPath(shape)

    reflection = QLinearGradient(
        QPointF(bounds.left(), bounds.top()), QPointF(bounds.left(), bounds.top() + bounds.height() * 0.42)
    )
    reflected = QColor(accent.lighter(155))
    reflected.setAlpha(56 if active else 28)
    reflection.setColorAt(0.0, reflected)
    transparent = QColor(reflected)
    transparent.setAlpha(0)
    reflection.setColorAt(1.0, transparent)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(reflection)
    painter.drawRect(QRectF(bounds.left(), bounds.top(), bounds.width(), bounds.height() * 0.42))
    painter.restore()
