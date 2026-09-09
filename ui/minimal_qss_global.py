"""ui/minimal_qss_global.py — QSS global minimaliste."""
from __future__ import annotations

from ui.themes import get_t


def minimal_global_qss(t: dict | None = None) -> str:
    t = t or get_t()
    panel, panel2, line, accent = t["panel"], t["panel2"], t["line"], t["accent"]
    ink, muted, bg = t["ink"], t["muted"], t["bg"]
    return f"""
    QFrame#expert_sidebar {{ background: {panel}; border-right: 1px solid {line}; }}
    QFrame#center_stage, QFrame#center_topbar {{ background: {panel}; border-bottom: 1px solid {line}; }}
    QFrame#status_column, QFrame#live_creations {{ background: {panel}; border-left: 1px solid {line}; }}
    QFrame#insight_rail {{ background: transparent; border: none; }}
    QFrame#npu_monitor_card, QFrame#freq_badge {{ border: 1px solid {line}; border-radius: 10px; background: {panel2}; }}
    QTabWidget#inspector_tabs::pane {{ border: none; background: {panel}; }}
    QTabBar::tab {{ background: {panel2}; color: {muted}; padding: 6px 12px; border: 1px solid {line}; border-bottom: none; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px; font-size: 10px; }}
    QTabBar::tab:selected {{ background: {panel}; color: {accent}; border-color: {accent}; }}
    QPushButton#nav:checked {{ background: rgba(212,149,106,0.15); border-color: {accent}; color: {accent}; }}
    QScrollBar:vertical {{ width: 7px; background: transparent; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {line}, stop:1 {accent}); border-radius: 4px; min-height: 24px; }}
    QScrollBar::handle:vertical:hover {{ background: {accent}; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
    QStatusBar {{ border-top: 1px solid {line}; background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {panel2}, stop:1 {panel}); color: {muted}; }}
    """
