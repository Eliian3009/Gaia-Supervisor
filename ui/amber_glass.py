"""Rendu verre ambre réaliste — formes rondes ou rectangulaires arrondies."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient, QPainterPathStroker

# Palette ambre / résine
AMBER_CORE = QColor(210, 138, 58)
AMBER_LIGHT = QColor(255, 236, 198)
AMBER_DEEP = QColor(72, 38, 10)
AMBER_GLOW = QColor(255, 200, 110)


def blend(c1: QColor, c2: QColor, t: float) -> QColor:
    t = max(0.0, min(1.0, t))
    return QColor(
        int(c1.red() + (c2.red() - c1.red()) * t),
        int(c1.green() + (c2.green() - c1.green()) * t),
        int(c1.blue() + (c2.blue() - c1.blue()) * t),
        int(c1.alpha() + (c2.alpha() - c1.alpha()) * t),
    )


def rounded_rect_path(rect: QRectF, radius: float) -> QPainterPath:
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    return path


def paint_amber_glass(
    painter: QPainter,
    shape: QPainterPath,
    bounds: QRectF,
    accent: QColor,
    *,
    checked: bool = False,
    hover: bool = False,
    glow: float = 0.0,
) -> None:
    """Dessine une capsule verre ambre dans `shape` (ellipse ou rectangle arrondi)."""
    cx = bounds.center().x()
    cy = bounds.center().y()
    w, h = bounds.width(), bounds.height()
    r = min(w, h) / 2.0

    glow_strength = max(glow, 0.28 if hover and not checked else 0.0)
    if glow_strength > 0.01:
        halo = blend(accent, AMBER_GLOW, 0.4)
        halo.setAlphaF(0.10 + 0.22 * glow_strength)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        expand = 4 + 2 * glow_strength
        painter.drawPath(_expand_path(shape, expand))

    # Ombre portée (profondeur)
    shadow = QPainterPath(shape)
    painter.save()
    painter.translate(0, 2.2)
    painter.setPen(Qt.PenStyle.NoPen)
    sh_col = QColor(0, 0, 0, 85 if checked else 55)
    painter.setBrush(sh_col)
    painter.drawPath(shadow)
    painter.restore()

    # Corps — dégradé ambre + accent
    radial = QRadialGradient(cx - w * 0.12, cy - h * 0.28, max(w, h) * 1.05)
    if checked:
        radial.setColorAt(0.0, blend(AMBER_LIGHT, accent.lighter(128), 0.62))
        radial.setColorAt(0.25, blend(AMBER_GLOW, accent.lighter(110), 0.55))
        radial.setColorAt(0.55, blend(AMBER_CORE, accent, 0.48))
        radial.setColorAt(0.82, blend(AMBER_DEEP, accent.darker(118), 0.55))
        radial.setColorAt(1.0, blend(AMBER_DEEP, accent.darker(135), 0.72))
    else:
        top = blend(AMBER_LIGHT, accent.lighter(135), 0.22)
        top.setAlpha(125 if hover else 100)
        mid = blend(AMBER_CORE, accent, 0.18)
        mid.setAlpha(68 if hover else 52)
        deep = blend(AMBER_DEEP, accent.darker(115), 0.3)
        deep.setAlpha(105)
        radial.setColorAt(0.0, top)
        radial.setColorAt(0.38, mid)
        radial.setColorAt(0.72, deep)
        radial.setColorAt(1.0, QColor(deep.red(), deep.green(), deep.blue(), 135))

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(radial))
    painter.drawPath(shape)

    # Vignette interne (épaisseur résine)
    vignette = QLinearGradient(bounds.topLeft(), bounds.bottomLeft())
    vignette.setColorAt(0.0, QColor(0, 0, 0, 0))
    vignette.setColorAt(0.72, QColor(0, 0, 0, 0))
    vignette.setColorAt(1.0, QColor(40, 18, 4, 75 if checked else 50))
    painter.setBrush(QBrush(vignette))
    painter.drawPath(shape)

    # Reflet spéculaire principal (bande haute)
    spec_h = h * 0.42
    spec = QPainterPath()
    spec.addRoundedRect(
        QRectF(bounds.left() + w * 0.08, bounds.top() + h * 0.06, w * 0.84, spec_h),
        min(r * 0.55, spec_h / 2),
        min(r * 0.55, spec_h / 2),
    )
    spec = spec.intersected(shape)
    shine = QLinearGradient(bounds.topLeft(), QPointF(bounds.left(), bounds.top() + spec_h))
    shine.setColorAt(0.0, QColor(255, 252, 245, 200 if checked else 165))
    shine.setColorAt(0.45, QColor(255, 235, 195, 70))
    shine.setColorAt(1.0, QColor(255, 220, 170, 0))
    painter.setBrush(QBrush(shine))
    painter.drawPath(spec)

    # Second reflet (tache lumineuse)
    glint = QPainterPath()
    glint.addEllipse(QPointF(bounds.left() + w * 0.22, bounds.top() + h * 0.20), w * 0.14, h * 0.10)
    glint = glint.intersected(shape)
    painter.setBrush(QColor(255, 255, 255, 95 if checked else 65))
    painter.drawPath(glint)

    # Reflet bas interne (rebond lumière dans l'ambre)
    floor = QPainterPath()
    floor.addRoundedRect(
        QRectF(bounds.left() + w * 0.15, bounds.bottom() - h * 0.28, w * 0.7, h * 0.18),
        h * 0.08,
        h * 0.08,
    )
    floor = floor.intersected(shape)
    floor_grad = QLinearGradient(
        QPointF(cx, bounds.bottom() - h * 0.28),
        QPointF(cx, bounds.bottom()),
    )
    floor_grad.setColorAt(0.0, QColor(255, 210, 140, 0))
    floor_grad.setColorAt(1.0, QColor(255, 180, 90, 55 if checked else 38))
    painter.setBrush(QBrush(floor_grad))
    painter.drawPath(floor)

    # Biseau — liseré clair haut/gauche, sombre bas/droite
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(255, 248, 230, 150), 1.0))
    painter.drawPath(shape)
    bevel_dark = blend(accent.darker(140), AMBER_DEEP, 0.5)
    bevel_dark.setAlpha(170 if checked else 120)
    painter.setPen(QPen(bevel_dark, 1.6))
    painter.drawPath(shape)


def _expand_path(path: QPainterPath, px: float) -> QPainterPath:
    stroker = QPainterPathStroker()
    stroker.setWidth(px * 2)
    stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return stroker.createStroke(path)


def paint_amber_glass_text(
    painter: QPainter,
    rect: QRectF,
    text: str,
    accent: QColor,
    *,
    checked: bool,
    font: QFont | None = None,
) -> None:
    painter.setFont(font or painter.font())
    if checked:
        ink = blend(accent.darker(165), AMBER_DEEP, 0.35)
        ink = QColor(max(0, ink.red()), max(0, ink.green()), max(0, ink.blue()), 245)
    else:
        ink = blend(accent.lighter(108), AMBER_LIGHT, 0.15)
    painter.setPen(ink)
    fm = QFontMetrics(painter.font())
    text_rect = fm.boundingRect(rect.toRect(), int(Qt.AlignmentFlag.AlignCenter), text)
    painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), text)
