"""QSS partagé — interface minimaliste Gaia-Opal v2."""
from __future__ import annotations

from ui.themes import get_t
from ui.ui_typography import chrome_px, organic_family_css


def minimal_shell_qss(t: dict | None = None) -> str:
    t = t or get_t()
    bg, panel, panel2 = t["bg"], t["panel"], t["panel2"]
    line, accent, ink, muted = t["line"], t["accent"], t["ink"], t["muted"]
    on_accent = t.get("on_accent", "#0c0a09")
    gold = t.get("gold", accent)
    red = t.get("red", "#e06050")
    fam = organic_family_css()

    return f"""
    QWidget#gaia_minimal_root {{
        background: {bg};
        font-family: {fam};
    }}
    QFrame#minimal_header,
    QFrame#minimal_agent_rail,
    QFrame#module_chip_bar,
    QFrame#skin_selector {{
        background: transparent;
        border: none;
    }}
    QFrame#minimal_header {{
        border-bottom: none;
    }}
    QFrame#minimal_agent_rail {{
        border-bottom: none;
    }}
    QFrame#module_chip_bar {{
        border-bottom: none;
    }}
    QScrollArea#suggestion_scroll {{
        background: transparent;
        border: none;
    }}
    QLabel#minimal_brand {{
        font-family: {fam};
        font-size: {chrome_px(18)}px;
        font-weight: 600;
        letter-spacing: 0.2px;
        color: {ink};
    }}
    QLabel#minimal_muted {{
        font-family: {fam};
        color: {muted};
        font-size: {chrome_px(10)}px;
    }}
    QComboBox#agent_combo {{
        font-family: {fam};
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 10px;
        padding: 3px 8px;
        min-height: 30px;
        font-size: {chrome_px(12)}px;
    }}
    QComboBox#agent_combo:hover {{
        border-color: {accent};
    }}
    QComboBox#agent_combo::drop-down {{
        border: none;
        width: 22px;
    }}
    QPushButton#header_tool_btn {{
        background: transparent;
        border: 1px solid {line};
        border-radius: 10px;
        font-size: {chrome_px(14)}px;
    }}
    QPushButton#header_tool_btn:hover {{
        border-color: {accent};
        background: {panel2};
    }}
    QPushButton#header_tool_btn:checked {{
        background: {accent}33;
        border-color: {accent};
    }}
    QScrollArea#minimal_chat_scroll {{
        background: {bg};
        border: none;
    }}
    QScrollArea#suggestion_scroll {{
        background: transparent;
        border: none;
    }}
    QPushButton#suggestion_chip,
    QPushButton#module_chip {{
        background: transparent;
        border: none;
    }}
    QFrame#module_chip_bar {{
        background: transparent;
        border: none;
    }}
    QFrame#gaia_expert_shell, QFrame#expert_stage_host {{
        background: {bg};
    }}
    QFrame#minimal_composer {{
        background: {panel};
        border-top: 1px solid {line};
    }}
    QLineEdit#minimal_input {{
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 12px;
        padding: 8px 12px;
        font-family: {fam};
        font-size: {chrome_px(14)}px;
    }}
    QLineEdit#minimal_input:focus {{
        border-color: {accent};
    }}
    QPushButton#send_btn {{
        background: {accent};
        border: none;
        border-radius: 21px;
        color: {on_accent};
        font-size: {chrome_px(16)}px;
        font-weight: 700;
    }}
    QPushButton#send_btn:hover {{
        background: {t.get('accent2', accent)};
    }}
    QPushButton#send_btn:disabled {{
        background: {panel2};
        color: {muted};
    }}
    QFrame#media_drawer {{
        background: {panel};
        border-top: 1px solid {line};
    }}
    QFrame#knowledge_drawer {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QFrame#knowledge_drawer QLabel {{
        color: {ink};
    }}
    QFrame#knowledge_drawer QTextEdit,
    QFrame#knowledge_drawer QPlainTextEdit {{
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 8px;
        padding: 6px;
        font-size: 12px;
    }}
    QFrame#knowledge_drawer QLineEdit {{
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 8px;
        padding: 5px 8px;
    }}
    QFrame#knowledge_drawer QPushButton {{
        background: {panel2};
        color: {ink};
        border: 1px solid {line};
        border-radius: 8px;
        padding: 5px 10px;
    }}
    QFrame#knowledge_drawer QPushButton:hover {{
        border-color: {accent};
    }}
    QPushButton#drawer_close {{
        background: transparent;
        border: 1px solid {line};
        border-radius: 8px;
        color: {muted};
    }}
    QLabel#knowledge_stats {{
        font-size: 10px;
        color: {muted};
        padding: 6px 8px;
        background: {panel2};
        border-radius: 8px;
    }}
    QFrame#min_inner_user {{
        background: {panel2};
        border-radius: 14px;
        border: 1px solid {accent}55;
    }}
    QFrame#min_inner_agent {{
        background: {panel};
        border-radius: 14px;
        border: 1px solid {line};
    }}
    QFrame#min_inner_tool {{
        background: #1a1814;
        border-radius: 14px;
        border: 1px solid {gold};
    }}
    QFrame#min_inner_knowledge {{
        background: #18141f;
        border-radius: 14px;
        border: 1px solid #a78bfa;
    }}
    QFrame#min_inner_error {{
        background: {panel2};
        border-radius: 14px;
        border: 1px solid {red};
    }}
    QFrame#min_inner_thought {{
        background: transparent;
        border: none;
    }}
  """


def minimal_global_qss(t: dict | None = None) -> str:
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
    QFrame#inspector_column,
    QFrame#status_column,
    QFrame#insight_rail,
    QFrame#live_creations {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QFrame#npu_monitor_card,
    QFrame#freq_badge {{
        border: 1px solid {line};
        border-radius: 10px;
        background: {panel2};
    }}
    QTabWidget#inspector_tabs::pane {{
        border: none;
        background: {panel};
    }}
    QTabBar::tab {{
        background: {panel2};
        color: {muted};
        padding: 6px 12px;
        border: 1px solid {line};
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        margin-right: 2px;
        font-size: 10px;
    }}
    QTabBar::tab:selected {{
        background: {panel};
        color: {accent};
        border-color: {accent};
    }}
    QPushButton#nav:checked {{
        background: {accent}22;
        border-color: {accent};
        color: {accent};
    }}
    QScrollBar:vertical {{
        width: 6px;
        background: {bg};
    }}
    QScrollBar::handle:vertical {{
        background: {line};
        border-radius: 3px;
    }}
    QStatusBar {{
        border-top: 1px solid {line};
        background: {panel};
        color: {muted};
    }}
    """


def insight_rail_qss(t: dict | None = None) -> str:
    """QSS ambre homogène — rail modèles + monitoring."""
    t = t or get_t()
    panel, panel2, line, accent, ink, muted = (
        t["panel"],
        t["panel2"],
        t["line"],
        t["accent"],
        t["ink"],
        t["muted"],
    )
    fam = organic_family_css()
    return f"""
    QFrame#insight_rail {{
        background: {panel};
        border-left: 2px solid {accent};
    }}
    QLabel#section_title {{
        font-family: {fam};
        color: {accent};
        font-size: {chrome_px(9)}px;
        font-weight: 700;
        letter-spacing: 0.6px;
        background: transparent;
    }}
    QFrame#insight_sep {{
        background: {line};
        max-height: 1px;
        border: none;
    }}
    QFrame#npu_monitor_card,
    QFrame#freq_badge {{
        background: {panel2};
        border: 1px solid {accent}55;
        border-radius: 12px;
    }}
    QFrame#insight_rail QLabel {{
        font-family: {fam};
        color: {ink};
        background: transparent;
    }}
    QProgressBar {{
        background: {panel2};
        border: 1px solid {line};
        border-radius: 5px;
        max-height: 7px;
    }}
    QProgressBar::chunk {{
        background: {accent};
        border-radius: 4px;
    }}
    """
