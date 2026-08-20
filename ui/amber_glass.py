"""Rendu verre ambre — relief maîtrisé, sans débordement."""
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


def paint_chrome_stack(painter: QPainter, rect: QRectF, *, line_color: str | None = None) -> None:
    """Fond unique pour la pile chrome — profondeur et vignette légère."""
    try:
        from ui.themes import get_t

        t = get_t()
        panel = QColor(t["panel"])
        panel2 = QColor(t["panel2"])
        line = QColor(line_color or t["line"])
        accent = QColor(t["accent"])
    except Exception:
        panel = QColor("#1a1614")
        panel2 = QColor("#221c18")
        line = QColor("#38322b")
        accent = QColor("#c87840")

    grad = QLinearGradient(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))
    grad.setColorAt(0.0, panel2.lighter(104))
    grad.setColorAt(0.35, panel2)
    grad.setColorAt(1.0, panel.darker(112))
    painter.fillRect(rect, grad)

    warm = QRadialGradient(QPointF(rect.center().x(), rect.top() + 8), rect.width() * 0.65)
    warm_glow = QColor(accent)
    warm_glow.setAlpha(12)
    warm.setColorAt(0.0, warm_glow)
    warm.setColorAt(1.0, QColor(0, 0, 0, 0))
    painter.fillRect(rect, warm)

    vignette = QRadialGradient(rect.center(), max(rect.width(), rect.height()) * 0.72)
    vignette.setColorAt(0.0, QColor(0, 0, 0, 0))
    vignette.setColorAt(1.0, QColor(0, 0, 0, 42))
    painter.fillRect(rect, vignette)

    painter.setPen(QPen(blend(accent.darker(160), line, 0.35), 1.2))
    painter.drawLine(QPointF(rect.left(), rect.bottom()), QPointF(rect.right(), rect.bottom()))


def paint_row_separator(painter: QPainter, rect: QRectF, *, line_color: str | None = None) -> None:
    """Séparateur fin entre rangées (pas de fond ambre)."""
    try:
        from ui.themes import get_t

        line = QColor(line_color or get_t()["line"])
    except Exception:
        line = QColor("#38322b")
    painter.setPen(QPen(line, 1))
    y = rect.bottom() - 0.5
    painter.drawLine(
        QPointF(rect.left() + 8, y),
        QPointF(rect.right() - 8, y),
    )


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
    clip_rect: QRectF | None = None,
) -> None:
    """Capsule verre ambre/cuivre — ombres et reflets contenus dans clip_rect."""
    rel = max(0.5, min(1.5, relief))
    if clip_rect is not None:
        painter.setClipRect(clip_rect)

    cx = bounds.center().x()
    cy = bounds.center().y()
    w, h = bounds.width(), bounds.height()
    r = min(w, h) / 2.0

    # Récupérer tokens de thème pour synchroniser le verre avec la palette active
    try:
        from ui.themes import get_t
        t = get_t()
        panel2 = QColor(t.get("panel2", "#241811"))
        panel = QColor(t.get("panel", "#19110d"))
        line = QColor(t.get("line", "#6a4934"))
        amber_core = blend(accent, AMBER_CORE, 0.4)
        amber_light = blend(accent.lighter(135), AMBER_LIGHT, 0.4)
        amber_deep = blend(panel2.darker(125), AMBER_DEEP, 0.4)
        amber_glow = blend(accent, AMBER_GLOW, 0.3)
    except Exception:
        panel2 = QColor("#241811")
        panel = QColor("#19110d")
        line = QColor("#6a4934")
        amber_core = AMBER_CORE
        amber_light = AMBER_LIGHT
        amber_deep = AMBER_DEEP
        amber_glow = AMBER_GLOW

    glow_strength = max(glow, 0.18 if hover and not checked else 0.0)
    if glow_strength > 0.02 and checked:
        halo = blend(accent, amber_glow, 0.35)
        halo.setAlpha(int(28 + 24 * glow_strength))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawPath(shape)

    # Ombre interne légère (pas de translate hors bounds)
    if not pressed:
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        sh = QColor(0, 0, 0, int(68 * rel))
        painter.setBrush(sh)
        sh_path = QPainterPath(shape)
        m = painter.worldTransform()
        painter.translate(0, 2.0 * rel)
        painter.drawPath(sh_path)
        painter.setTransform(m)
        painter.restore()

    if not pressed:
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        sh2 = QColor(0, 0, 0, int(28 * rel))
        painter.setBrush(sh2)
        sh_path2 = QPainterPath(shape)
        tm = painter.worldTransform()
        painter.translate(0, 3.2 * rel)
        painter.drawPath(sh_path2)
        painter.setTransform(tm)
        painter.restore()

    # Bord interne sombre (creux)
    if not pressed:
        painter.save()
        inner = QPainterPath(shape)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(0, 0, 0, int(72 * rel)), 1.3))
        painter.drawPath(inner)
        painter.restore()

    body = QPainterPath(shape)
    if pressed:
        painter.translate(0, 0.8 * rel)

    radial = QRadialGradient(cx - w * 0.12, cy - h * 0.28, max(w, h) * 1.05)
    if checked:
        radial.setColorAt(0.0, blend(amber_light, accent.lighter(130), 0.65))
        radial.setColorAt(0.35, blend(amber_core, accent, 0.55))
        radial.setColorAt(1.0, blend(amber_deep, accent.darker(130), 0.75))
    else:
        # État idle : verre fumé sombre mat, plus sombre et moins saturé que l'état actif
        top = blend(panel2.lighter(115), accent, 0.12)
        top.setAlpha(110 if hover else 90)
        mid = blend(panel2, accent.darker(120), 0.08)
        mid.setAlpha(85 if hover else 70)
        deep = blend(panel.darker(120), QColor(0, 0, 0), 0.4)
        deep.setAlpha(120)
        radial.setColorAt(0.0, top)
        radial.setColorAt(0.45, mid)
        radial.setColorAt(1.0, deep)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(radial))
    painter.drawPath(body)

    spec_h = h * 0.40
    spec = QPainterPath()
    spec.addRoundedRect(
        QRectF(bounds.left() + w * 0.10, bounds.top() + h * 0.08, w * 0.80, spec_h),
        min(r * 0.45, spec_h / 2),
        min(r * 0.45, spec_h / 2),
    )
    spec = spec.intersected(body)
    shine = QLinearGradient(bounds.topLeft(), QPointF(bounds.left(), bounds.top() + spec_h))
    shine.setColorAt(0.0, QColor(255, 252, 245, int(165 if checked else 85)))
    shine.setColorAt(1.0, blend(accent.lighter(150), QColor(255, 255, 255, 0), 0.3))
    painter.setBrush(QBrush(shine))
    painter.drawPath(spec)

    glint = QPainterPath()
    glint.addEllipse(QPointF(bounds.left() + w * 0.26, bounds.top() + h * 0.20), w * 0.12, h * 0.09)
    glint = glint.intersected(body)
    painter.setBrush(QColor(255, 255, 255, 70 if checked else 30))
    painter.drawPath(glint)

    painter.setBrush(Qt.BrushStyle.NoBrush)
    rim_color = blend(accent.lighter(140), AMBER_RIM, 0.4)
    rim_color.setAlpha(180 if checked else 90)
    painter.setPen(QPen(rim_color, 1.0))
    painter.drawPath(body)
    
    dark_contour = blend(line, accent.darker(150), 0.4)
    dark_contour.setAlpha(195 if checked else 140)
    painter.setPen(QPen(dark_contour, 1.4))
    painter.drawPath(body)

    if checked:
        rim_hi = blend(amber_light, accent.lighter(120), 0.5)
        rim_hi.setAlpha(120)
        painter.setPen(QPen(rim_hi, 0.9))
        painter.drawPath(body)

    if pressed:
        painter.translate(0, -0.8 * rel)

    if clip_rect is not None:
        painter.setClipping(False)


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
    try:
        from ui.themes import get_t
        t = get_t()
        on_accent = QColor(t.get("on_accent", "#190d07"))
        ink = QColor(t.get("ink", "#f7eadc"))
        muted = QColor(t.get("muted", "#c8a889"))
    except Exception:
        on_accent = QColor("#190d07")
        ink = QColor("#f7eadc")
        muted = QColor("#c8a889")

    if checked:
        text_pen = on_accent
    else:
        text_pen = ink
    painter.setPen(text_pen)
    painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), text)


