"""QSS complémentaire — interface v3 (inspecteur, sidebar agents)."""
from __future__ import annotations

from ui.themes import get_t


def inspector_column_qss(t: dict | None = None) -> str:
    t = t or get_t()
    panel, panel2, line, accent, ink, muted = (
        t["panel"], t["panel2"], t["line"], t["accent"], t["ink"], t["muted"],
    )
    return f"""
    QFrame#inspector_column {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QTabWidget#inspector_tabs::pane {{
        border: none;
        background: {panel};
        top: -1px;
    }}
    QTabWidget#inspector_tabs QTabBar::tab {{
        background: {panel2};
        color: {muted};
        border: 1px solid {line};
        border-bottom: none;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        padding: 8px 14px;
        margin-right: 4px;
        font-size: 11px;
        font-weight: 600;
    }}
    QTabWidget#inspector_tabs QTabBar::tab:selected {{
        background: {panel};
        color: {accent};
        border-color: {accent};
    }}
    QTabWidget#inspector_tabs QTabBar::tab:hover {{
        color: {ink};
    }}
    """


def agent_rail_qss(color: str) -> str:
    return f"background: {color}; border-radius: 2px; min-width: 3px; max-width: 3px;"
