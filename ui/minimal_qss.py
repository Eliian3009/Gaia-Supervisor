"""QSS partagé — interface minimaliste Gaia-Opal (shell + extensions globales)."""
from __future__ import annotations

from ui.themes import get_t


def minimal_shell_qss(t: dict | None = None) -> str:
    """Styles du shell chat minimal (header, chips, input, savoir)."""
    t = t or get_t()
    bg, panel, panel2 = t["bg"], t["panel"], t["panel2"]
    line, accent, ink, muted = t["line"], t["accent"], t["ink"], t["muted"]
    on_accent = t.get("on_accent", "#0c0a09")
    gold = t.get("gold", accent)
    red = t.get("red", "#e06050")

    return f"""
    QWidget#gaia_minimal_root, QWidget#gaia_minimal_main {{
        background: {bg};
    }}
    QFrame#minimal_header {{
        background: {panel};
        border-bottom: 1px solid {line};
    }}
    QPushButton#agent_chip {{
        background: transparent;
        border: 1px solid {line};
        border-radius: 18px;
        font-size: 16px;
        min-width: 36px;
        min-height: 36px;
        padding: 0;
    }}
    QPushButton#agent_chip:hover {{
        border-color: {accent};
        background: {panel2};
    }}
    QPushButton#agent_chip:checked {{
        background: {accent}33;
        border-color: {accent};
    }}
    QPushButton#suggestion_chip {{
        background: {panel2};
        border: 1px solid {line};
        border-radius: 14px;
        padding: 4px 12px;
        color: {muted};
        font-size: 11px;
    }}
    QPushButton#suggestion_chip:hover {{
        border-color: {accent};
        color: {ink};
    }}
    QFrame#minimal_input_bar {{
        background: {panel};
        border-top: 1px solid {line};
    }}
    QPushButton#send_btn {{
        background: {accent};
        border: none;
        border-radius: 22px;
        color: {on_accent};
        font-size: 18px;
        font-weight: 700;
    }}
    QPushButton#send_btn:hover {{
        background: {t.get('accent2', accent)};
    }}
    QPushButton#send_btn:disabled {{
        background: {panel2};
        color: {muted};
    }}
    QFrame#knowledge_center {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QFrame#knowledge_center QLabel {{
        color: {ink};
    }}
    QFrame#knowledge_center QTextEdit,
    QFrame#knowledge_center QPlainTextEdit {{
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 10px;
        padding: 8px;
        font-size: 12px;
    }}
    QFrame#knowledge_center QLineEdit {{
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 10px;
        padding: 6px 10px;
    }}
    QFrame#knowledge_center QPushButton {{
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 10px;
        padding: 6px 12px;
    }}
    QFrame#knowledge_center QPushButton:hover {{
        border-color: {accent};
    }}
    QFrame#min_inner_user {{
        background: {panel2};
        border-radius: 16px;
        border: 1px solid {line};
    }}
    QFrame#min_inner_agent {{
        background: {panel};
        border-radius: 16px;
        border: 1px solid {line};
    }}
    QFrame#min_inner_tool {{
        background: #1a1814;
        border-radius: 16px;
        border: 1px solid {gold};
    }}
    QFrame#min_inner_knowledge {{
        background: #18141f;
        border-radius: 16px;
        border: 1px solid #a78bfa;
    }}
    QFrame#min_inner_error {{
        background: {panel2};
        border-radius: 16px;
        border: 1px solid {red};
    }}
    QFrame#min_inner_thought {{
        background: transparent;
        border: none;
    }}
    """


def minimal_global_qss(t: dict | None = None) -> str:
    """Extensions globales quand le thème « Gaia Minimal » est actif."""
    t = t or get_t()
    if not t.get("minimal"):
        return ""
    panel, panel2, line, accent = t["panel"], t["panel2"], t["line"], t["accent"]
    ink, muted, bg = t["ink"], t["muted"], t["bg"]
    return f"""
    QFrame#expert_sidebar {{
        background: {panel};
        border-right: 1px solid {line};
    }}
    QFrame#center_stage,
    QFrame#center_topbar {{
        background: {panel};
        border-bottom: 1px solid {line};
    }}
    QFrame#status_column {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QFrame#live_creations {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QPushButton#nav {{
        border-radius: 10px;
        padding: 8px 12px;
        border: 1px solid transparent;
    }}
    QPushButton#nav:checked {{
        background: {accent}22;
        border-color: {accent};
        color: {accent};
    }}
    QScrollBar:vertical {{
        width: 8px;
        background: {bg};
    }}
    QScrollBar::handle:vertical {{
        background: {line};
        border-radius: 4px;
    }}
    QStatusBar {{
        border-top: 1px solid {line};
        background: {panel};
        color: {muted};
        font-family: 'Segoe UI', sans-serif;
    }}
    """
