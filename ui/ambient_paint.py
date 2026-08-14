"""Fonds ambiants — dégradés chauds, vignette, verre (Orange Rouille)."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPen, QRadialGradient


def _hex_rgba(hex_color: str, alpha: float) -> QColor:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    c = QColor(r, g, b)
    c.setAlphaF(max(0.0, min(1.0, alpha)))
    return c


def theme_tokens() -> dict:
    try:
        from ui.themes import get_t

        return get_t()
    except Exception:
        return {
            "bg": "#0e0805",
            "panel": "#181008",
            "panel2": "#261610",
            "line": "#6b4428",
            "accent": "#f09040",
            "accent2": "#ffc070",
        }


def paint_ambient_panel(painter: QPainter, rect: QRectF, *, warm: bool = True) -> None:
    """Fond profond avec halo ambre en haut — zone centrale / chat."""
    t = theme_tokens()
    bg = QColor(t["bg"])
    panel = QColor(t["panel"])
    accent = QColor(t["accent"])

    grad = QLinearGradient(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))
    grad.setColorAt(0.0, panel.lighter(112))
    grad.setColorAt(0.35, bg.darker(102))
    grad.setColorAt(1.0, bg)
    painter.fillRect(rect, grad)

    if warm:
        halo = QRadialGradient(QPointF(rect.center().x(), rect.top() + rect.height() * 0.12), rect.width() * 0.55)
        glow = QColor(accent)
        glow.setAlpha(28)
        halo.setColorAt(0.0, glow)
        halo.setColorAt(0.55, QColor(accent.red(), accent.green(), accent.blue(), 8))
        halo.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.fillRect(rect, halo)

    vignette = QRadialGradient(rect.center(), max(rect.width(), rect.height()) * 0.78)
    vignette.setColorAt(0.0, QColor(0, 0, 0, 0))
    vignette.setColorAt(1.0, QColor(0, 0, 0, 48))
    painter.fillRect(rect, vignette)


def paint_insight_rail_bg(painter: QPainter, rect: QRectF) -> None:
    """Colonne droite — verre cuivré avec liseré lumineux."""
    t = theme_tokens()
    panel = QColor(t["panel"])
    panel2 = QColor(t["panel2"])
    accent = QColor(t["accent"])
    line = QColor(t["line"])

    grad = QLinearGradient(QPointF(rect.right(), rect.top()), QPointF(rect.left(), rect.top()))
    grad.setColorAt(0.0, panel2.lighter(108))
    grad.setColorAt(0.18, panel)
    grad.setColorAt(1.0, panel.darker(108))
    painter.fillRect(rect, grad)

    rim = QLinearGradient(QPointF(rect.left(), rect.top()), QPointF(rect.left() + 3, rect.top()))
    rim.setColorAt(0.0, QColor(accent.red(), accent.green(), accent.blue(), 0))
    rim.setColorAt(0.35, QColor(accent.red(), accent.green(), accent.blue(), 200))
    rim.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 60))
    painter.fillRect(QRectF(rect.left(), rect.top(), 3, rect.height()), rim)

    painter.setPen(QPen(_hex_rgba(t["line"], 0.55), 1))
    painter.drawLine(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))


def ambient_stage_qss(t: dict | None = None) -> str:
    """QSS dégradé pour hosts de stage (sans paintEvent custom)."""
    t = t or theme_tokens()
    bg, panel, panel2, accent, line = t["bg"], t["panel"], t["panel2"], t["accent"], t["line"]
    return f"""
    QWidget#expert_stage_host, QWidget#gaia_minimal_root {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {panel2}, stop:0.25 {bg}, stop:1 {bg});
    }}
    QScrollArea#minimal_chat_scroll {{
        background: qradialgradient(cx:0.5, cy:0.15, radius:0.9,
            fx:0.5, fy:0.1,
            stop:0 {panel2}, stop:0.45 {bg}, stop:1 {bg});
        border: none;
    }}
    QFrame#minimal_composer {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 transparent, stop:0.15 {panel}, stop:1 {panel});
        border-top: 1px solid {line};
    }}
    QFrame#stage_inner_glow {{
        border: 1px solid {accent}33;
        border-radius: 16px;
        background: {panel}88;
    }}
    """
