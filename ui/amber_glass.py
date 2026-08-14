"""Rendu verre ambre réaliste — relief prononcé, formes variées."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
    QPainterPathStroker,
)

AMBER_CORE = QColor(210, 138, 58)
AMBER_LIGHT = QColor(255, 242, 210)
AMBER_DEEP = QColor(58, 28, 6)
AMBER_GLOW = QColor(255, 195, 95)
AMBER_RIM = QColor(255, 248, 228)


def blend(c1: QColor, c2: QColor, t: float) -> QColor:
    t = max(0.0, min(1.0, t))
    return QColor(
        int(c1.red() + (c2.red() - c1.red()) * t),
        int(c1.green() + (c2.green() - c1.green()) * t),
        int(c1.blue() + (c2.blue() - c1.blue()) * t),
        int(c1.alpha() + (c2.alpha() - c1.alpha()) * t),
    )


def theme_accent() -> QColor:
    try:
        from ui.themes import get_t

        return QColor(get_t().get("accent", "#c87840"))
    except Exception:
        return QColor("#c87840")


def rounded_rect_path(rect: QRectF, radius: float) -> QPainterPath:
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    return path


def _expand_path(path: QPainterPath, px: float) -> QPainterPath:
    stroker = QPainterPathStroker()
    stroker.setWidth(px * 2)
    stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return stroker.createStroke(path)


def paint_amber_glass(
    painter: QPainter,
    shape: QPainterPath,
    bounds: QRectF,
    accent: QColor,
    *,
    checked: bool = False,
    hover: bool = False,
    glow: float = 0.0,
    pressed: bool = False,
    relief: float = 1.0,
) -> None:
    """Capsule verre ambre avec relief 3D (ombre, biseau, reflets)."""
    rel = max(0.5, relief)
    cx = bounds.center().x()
    cy = bounds.center().y()
    w, h = bounds.width(), bounds.height()
    r = min(w, h) / 2.0
    lift = 0.0 if pressed else (2.5 * rel if checked else 1.2 * rel)

    glow_strength = max(glow, 0.32 if hover and not checked else 0.0)
    if glow_strength > 0.01:
        halo = blend(accent, AMBER_GLOW, 0.45)
        halo.setAlphaF((0.14 + 0.26 * glow_strength) * rel)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawPath(_expand_path(shape, (5 + 2 * glow_strength) * rel))

    # Ombre diffuse (relief)
    painter.save()
    painter.translate(0, (3.5 + lift * 0.4) * rel)
    painter.setPen(Qt.PenStyle.NoPen)
    soft = QColor(0, 0, 0, int(45 * rel))
    painter.setBrush(soft)
    painter.drawPath(_expand_path(shape, 2.5 * rel))
    painter.restore()

    # Ombre portée contact
    painter.save()
    painter.translate(0, (1.8 + (0.0 if pressed else 1.2)) * rel)
    painter.setPen(Qt.PenStyle.NoPen)
    sh_col = QColor(0, 0, 0, int((110 if checked else 75) * rel))
    painter.setBrush(sh_col)
    painter.drawPath(shape)
    painter.restore()

    body = QPainterPath(shape)
    if pressed:
        painter.translate(0, 1.2 * rel)

    # Corps résine
    radial = QRadialGradient(cx - w * 0.14, cy - h * 0.32, max(w, h) * 1.15)
    if checked:
        radial.setColorAt(0.0, blend(AMBER_LIGHT, accent.lighter(130), 0.68))
        radial.setColorAt(0.22, blend(AMBER_GLOW, accent.lighter(112), 0.58))
        radial.setColorAt(0.52, blend(AMBER_CORE, accent, 0.52))
        radial.setColorAt(0.78, blend(AMBER_DEEP, accent.darker(115), 0.58))
        radial.setColorAt(1.0, blend(AMBER_DEEP, accent.darker(140), 0.78))
    else:
        top = blend(AMBER_LIGHT, accent.lighter(140), 0.26)
        top.setAlpha(int((135 if hover else 108) * rel))
        mid = blend(AMBER_CORE, accent, 0.2)
        mid.setAlpha(int((78 if hover else 62) * rel))
        deep = blend(AMBER_DEEP, accent.darker(118), 0.35)
        deep.setAlpha(int(118 * rel))
        radial.setColorAt(0.0, top)
        radial.setColorAt(0.35, mid)
        radial.setColorAt(0.7, deep)
        radial.setColorAt(1.0, QColor(deep.red(), deep.green(), deep.blue(), int(150 * rel)))

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(radial))
    painter.drawPath(body)

    # Rainure bas (épaisseur)
    groove = QLinearGradient(bounds.topLeft(), bounds.bottomLeft())
    groove.setColorAt(0.0, QColor(0, 0, 0, 0))
    groove.setColorAt(0.65, QColor(0, 0, 0, 0))
    groove.setColorAt(1.0, QColor(20, 8, 2, int((95 if checked else 65) * rel)))
    painter.setBrush(QBrush(groove))
    painter.drawPath(body)

    # Biseau haut lumineux
    bevel_top = QPainterPath()
    bevel_top.addRoundedRect(
        QRectF(bounds.left() + 2, bounds.top() + 1.5, w - 4, h * 0.22),
        min(r * 0.4, h * 0.1),
        min(r * 0.4, h * 0.1),
    )
    bevel_top = bevel_top.intersected(body)
    top_grad = QLinearGradient(bounds.topLeft(), QPointF(bounds.left(), bounds.top() + h * 0.22))
    top_grad.setColorAt(0.0, QColor(255, 255, 250, int(220 * rel)))
    top_grad.setColorAt(1.0, QColor(255, 255, 250, 0))
    painter.setBrush(QBrush(top_grad))
    painter.drawPath(bevel_top)

    # Reflet spéculaire principal
    spec_h = h * 0.46
    spec = QPainterPath()
    spec.addRoundedRect(
        QRectF(bounds.left() + w * 0.07, bounds.top() + h * 0.05, w * 0.86, spec_h),
        min(r * 0.5, spec_h / 2),
        min(r * 0.5, spec_h / 2),
    )
    spec = spec.intersected(body)
    shine = QLinearGradient(bounds.topLeft(), QPointF(bounds.left(), bounds.top() + spec_h))
    shine.setColorAt(0.0, QColor(255, 252, 245, int((215 if checked else 175) * rel)))
    shine.setColorAt(0.4, QColor(255, 238, 200, int(85 * rel)))
    shine.setColorAt(1.0, QColor(255, 220, 170, 0))
    painter.setBrush(QBrush(shine))
    painter.drawPath(spec)

    # Tache lumineuse
    glint = QPainterPath()
    glint.addEllipse(QPointF(bounds.left() + w * 0.24, bounds.top() + h * 0.18), w * 0.15, h * 0.11)
    glint = glint.intersected(body)
    painter.setBrush(QColor(255, 255, 255, int((115 if checked else 80) * rel)))
    painter.drawPath(glint)

    # Reflet bas interne
    floor = QPainterPath()
    floor.addRoundedRect(
        QRectF(bounds.left() + w * 0.12, bounds.bottom() - h * 0.30, w * 0.76, h * 0.20),
        h * 0.09,
        h * 0.09,
    )
    floor = floor.intersected(body)
    floor_grad = QLinearGradient(
        QPointF(cx, bounds.bottom() - h * 0.30),
        QPointF(cx, bounds.bottom() - 1),
    )
    floor_grad.setColorAt(0.0, QColor(255, 210, 140, 0))
    floor_grad.setColorAt(1.0, QColor(255, 175, 80, int((70 if checked else 48) * rel)))
    painter.setBrush(QBrush(floor_grad))
    painter.drawPath(floor)

    # Contour — highlight haut-gauche + ombre bas-droite
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(AMBER_RIM, max(1.0, 1.1 * rel)))
    painter.drawPath(body)
    dark = blend(accent.darker(150), AMBER_DEEP, 0.55)
    dark.setAlpha(int((185 if checked else 140) * rel))
    painter.setPen(QPen(dark, max(1.6, 1.9 * rel)))
    painter.drawPath(body)

    if pressed:
        painter.translate(0, -1.2 * rel)


def paint_amber_glass_panel(
    painter: QPainter,
    rect: QRectF,
    *,
    radius: float = 0.0,
    relief: float = 0.65,
) -> None:
    """Fond de panneau avec léger relief ambre (barres, headers)."""
    accent = theme_accent()
    if radius > 0:
        shape = rounded_rect_path(rect, radius)
    else:
        shape = QPainterPath()
        shape.addRect(rect)
    paint_amber_glass(
        painter,
        shape,
        rect,
        accent,
        checked=False,
        hover=False,
        glow=0.0,
        relief=relief * 0.55,
    )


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
        ink = blend(accent.darker(170), AMBER_DEEP, 0.4)
        ink = QColor(max(0, ink.red()), max(0, ink.green()), max(0, ink.blue()), 250)
    else:
        ink = blend(accent.lighter(112), AMBER_LIGHT, 0.2)
    # Ombre texte (relief)
    shadow = QColor(0, 0, 0, 55)
    painter.setPen(shadow)
    painter.drawText(rect.translated(0, 1), int(Qt.AlignmentFlag.AlignCenter), text)
    painter.setPen(ink)
    painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), text)
