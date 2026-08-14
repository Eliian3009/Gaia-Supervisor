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


def _shade_hex(hex_color: str, factor: float) -> str:
    """Assombrit (factor < 1) ou éclaircit une couleur hex."""
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r = max(0, min(255, int(int(h[0:2], 16) * factor)))
    g = max(0, min(255, int(int(h[2:4], 16) * factor)))
    b = max(0, min(255, int(int(h[4:6], 16) * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


def _dark_gradient_stops(t: dict) -> dict[str, str]:
    """Palette dégradé profond — halo discret en haut, fond quasi noir en bas."""
    bg, panel, panel2 = t["bg"], t["panel"], t["panel2"]
    return {
        "top": _shade_hex(panel2, 0.72),
        "upper": _shade_hex(panel, 0.58),
        "mid": _shade_hex(bg, 0.82),
        "deep": _shade_hex(bg, 0.52),
        "floor": _shade_hex(bg, 0.32),
    }


def paint_ambient_panel(painter: QPainter, rect: QRectF, *, warm: bool = True) -> None:
    """Fond profond avec halo ambre discret — zone centrale / chat."""
    t = theme_tokens()
    stops = _dark_gradient_stops(t)
    accent = QColor(t["accent"])

    grad = QLinearGradient(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))
    grad.setColorAt(0.0, QColor(stops["top"]))
    grad.setColorAt(0.22, QColor(stops["upper"]))
    grad.setColorAt(0.55, QColor(stops["mid"]))
    grad.setColorAt(0.85, QColor(stops["deep"]))
    grad.setColorAt(1.0, QColor(stops["floor"]))
    painter.fillRect(rect, grad)

    if warm:
        halo = QRadialGradient(QPointF(rect.center().x(), rect.top() + rect.height() * 0.10), rect.width() * 0.48)
        glow = QColor(accent)
        glow.setAlpha(14)
        halo.setColorAt(0.0, glow)
        halo.setColorAt(0.5, QColor(accent.red(), accent.green(), accent.blue(), 4))
        halo.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.fillRect(rect, halo)

    vignette = QRadialGradient(rect.center(), max(rect.width(), rect.height()) * 0.82)
    vignette.setColorAt(0.0, QColor(0, 0, 0, 0))
    vignette.setColorAt(0.65, QColor(0, 0, 0, 24))
    vignette.setColorAt(1.0, QColor(0, 0, 0, 72))
    painter.fillRect(rect, vignette)


def paint_insight_rail_bg(painter: QPainter, rect: QRectF) -> None:
    """Colonne droite — verre cuivré sombre avec liseré lumineux."""
    t = theme_tokens()
    stops = _dark_gradient_stops(t)
    accent = QColor(t["accent"])

    grad = QLinearGradient(QPointF(rect.right(), rect.top()), QPointF(rect.left(), rect.top()))
    grad.setColorAt(0.0, QColor(stops["upper"]))
    grad.setColorAt(0.25, QColor(stops["mid"]))
    grad.setColorAt(1.0, QColor(stops["floor"]))
    painter.fillRect(rect, grad)

    depth = QLinearGradient(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))
    depth.setColorAt(0.0, QColor(0, 0, 0, 0))
    depth.setColorAt(1.0, QColor(0, 0, 0, 40))
    painter.fillRect(rect, depth)

    rim = QLinearGradient(QPointF(rect.left(), rect.top()), QPointF(rect.left() + 3, rect.top()))
    rim.setColorAt(0.0, QColor(accent.red(), accent.green(), accent.blue(), 0))
    rim.setColorAt(0.35, QColor(accent.red(), accent.green(), accent.blue(), 160))
    rim.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 40))
    painter.fillRect(QRectF(rect.left(), rect.top(), 3, rect.height()), rim)

    painter.setPen(QPen(_hex_rgba(t["line"], 0.35), 1))
    painter.drawLine(QPointF(rect.left(), rect.top()), QPointF(rect.left(), rect.bottom()))


def ambient_stage_qss(t: dict | None = None) -> str:
    """QSS dégradé profond pour hosts de stage (sans paintEvent custom)."""
    t = t or theme_tokens()
    accent, line = t["accent"], t["line"]
    s = _dark_gradient_stops(t)
    panel = t["panel"]
    return f"""
    QWidget#expert_stage_host, QWidget#gaia_minimal_root {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {s['top']}, stop:0.18 {s['upper']},
            stop:0.5 {s['mid']}, stop:0.82 {s['deep']}, stop:1 {s['floor']});
    }}
    QScrollArea#minimal_chat_scroll {{
        background: qradialgradient(cx:0.5, cy:0.12, radius:1.05,
            fx:0.5, fy:0.08,
            stop:0 {s['top']}, stop:0.32 {s['mid']},
            stop:0.68 {s['deep']}, stop:1 {s['floor']});
        border: none;
    }}
    QFrame#minimal_composer {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 transparent, stop:0.12 {_shade_hex(panel, 0.45)}, stop:1 {s['floor']});
        border-top: 1px solid {_shade_hex(line, 0.55)};
    }}
    QFrame#stage_inner_glow {{
        border: 1px solid {accent}33;
        border-radius: 16px;
        background: {panel}88;
    }}
    """
