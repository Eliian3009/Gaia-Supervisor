"""Styles partagés — cartes Gaia Crystal (sidebar, colonne état, modules)."""
from __future__ import annotations

# Tokens Gaia Crystal
C_BG = "#0a0e12"
C_PANEL = "#141a20"
C_PANEL2 = "#1c2430"
C_LINE = "#2a3548"
C_ACCENT = "#5eead4"
C_ACCENT_DIM = "#0d9488"
C_MUTED = "#8896a8"
C_INK = "#e2e8f0"
C_OK = "#5fd38a"
C_WARN = "#fbbf24"
C_ERR = "#f87171"

STATUS_COLORS = {
    "ok": C_OK,
    "warn": C_WARN,
    "err": C_ERR,
    "idle": C_MUTED,
}

CARD_QSS = f"""
QFrame#status_card, QFrame#module_card, QFrame#nav_group {{
    background: {C_PANEL2};
    border: 1px solid {C_LINE};
    border-radius: 10px;
}}
QFrame#status_card:hover, QFrame#module_card:hover, QFrame#nav_group:hover {{
    border-color: rgba(94, 234, 212, 0.35);
}}
QFrame#module_header {{
    background: {C_PANEL2};
    border: 1px solid {C_LINE};
    border-radius: 12px;
}}
QLabel#card_title, QLabel#module_title {{
    color: {C_ACCENT};
    font-size: 13px;
    font-weight: 700;
    background: transparent;
}}
QLabel#card_body, QLabel#module_subtitle {{
    color: {C_MUTED};
    font-size: 10px;
    background: transparent;
    line-height: 1.35;
}}
QLabel#nav_group_title {{
    color: {C_ACCENT};
    font-size: 10px;
    font-weight: 700;
    background: transparent;
}}
QPushButton#nav_module {{
    background: transparent;
    color: {C_INK};
    border: none;
    border-radius: 8px;
    padding: 6px 8px;
    text-align: left;
    font-size: 11px;
}}
QPushButton#nav_module:hover {{
    background: rgba(94, 234, 212, 0.08);
    color: {C_ACCENT};
}}
QPushButton#nav_module:checked {{
    background: rgba(94, 234, 212, 0.14);
    border-left: 3px solid {C_ACCENT};
    color: {C_ACCENT};
    font-weight: 600;
}}
QPushButton#card_action {{
    background: transparent;
    color: {C_MUTED};
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 2px 6px;
    font-size: 9px;
}}
QPushButton#card_action:hover {{
    color: {C_ACCENT};
    border-color: {C_LINE};
    background: rgba(94, 234, 212, 0.06);
}}
QPushButton#refresh_btn {{
    background: {C_PANEL2};
    color: {C_MUTED};
    border: 1px solid {C_LINE};
    border-radius: 14px;
    padding: 4px 10px;
    font-size: 10px;
}}
QPushButton#refresh_btn:hover {{
    color: {C_ACCENT};
    border-color: {C_ACCENT_DIM};
}}
QProgressBar {{
    background: {C_PANEL};
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}}
QProgressBar::chunk {{
    border-radius: 4px;
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {C_ACCENT_DIM}, stop:1 {C_ACCENT});
}}
QTextEdit#preview_box, QLabel#friendly_result {{
    background: {C_PANEL};
    color: {C_INK};
    border: 1px solid {C_LINE};
    border-radius: 8px;
    padding: 8px;
    font-size: 11px;
}}
QLabel#tier_badge {{
    color: {C_MUTED};
    font-size: 9px;
    padding: 2px 8px;
    background: {C_PANEL};
    border: 1px solid {C_LINE};
    border-radius: 10px;
}}
"""


def shell_qss(panel: str, line: str, *, border_side: str = "left") -> str:
    """QSS de coque (sidebar ou colonne état)."""
    border = f"border-{border_side}:1px solid {line};"
    return (
        CARD_QSS
        + f"\nQFrame#status_column, QFrame#expert_sidebar {{ background:{panel}; {border} }}"
    )


def status_dot_style(level: str) -> str:
    color = STATUS_COLORS.get(level, C_WARN)
    return f"color:{color}; font-size:10px;"
