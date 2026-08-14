"""QSS partagé — interface minimaliste Gaia-Opal v2."""
from __future__ import annotations

from ui.ambient_paint import ambient_stage_qss, _shade_hex
from ui.themes import get_t
from ui.ui_typography import chrome_px, organic_family_css


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def minimal_shell_qss(t: dict | None = None) -> str:
    t = t or get_t()
    bg, panel, panel2 = t["bg"], t["panel"], t["panel2"]
    line, accent, ink, muted = t["line"], t["accent"], t["ink"], t["muted"]
    on_accent = t.get("on_accent", "#0c0a09")
    gold = t.get("gold", accent)
    red = t.get("red", "#e06050")
    accent2 = t.get("accent2", accent)
    fam = organic_family_css()
    amb = ambient_stage_qss(t)

    return f"""
    {amb}
    QWidget#gaia_minimal_root {{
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
        border-top: 1px solid {line};
    }}
    QLineEdit#minimal_input {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {panel2}, stop:1 {panel});
        color: {ink};
        border: 1px solid {_rgba(line, 0.85)};
        border-radius: 14px;
        padding: 10px 14px;
        font-family: {fam};
        font-size: {chrome_px(14)}px;
    }}
    QLineEdit#minimal_input:focus {{
        border: 1px solid {accent};
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {_rgba(accent, 0.12)}, stop:1 {panel});
    }}
    QPushButton#send_btn {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {accent2}, stop:0.5 {accent}, stop:1 {_rgba(accent, 0.85)});
        border: 1px solid {_rgba(accent2, 0.55)};
        border-radius: 21px;
        color: {on_accent};
        font-size: {chrome_px(16)}px;
        font-weight: 700;
    }}
    QPushButton#send_btn:hover {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {accent2}, stop:1 {accent});
        border-color: {accent2};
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
        background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
            stop:0 {_rgba(accent, 0.18)}, stop:1 {panel2});
        border-radius: 16px;
        border: 1px solid {_rgba(accent, 0.45)};
    }}
    QFrame#min_inner_agent {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {panel2}, stop:1 {panel});
        border-radius: 16px;
        border: 1px solid {_rgba(line, 0.9)};
    }}
    QFrame#min_inner_tool {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {_rgba(gold, 0.14)}, stop:1 {panel});
        border-radius: 16px;
        border: 1px solid {_rgba(gold, 0.55)};
    }}
    QFrame#min_inner_knowledge {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {_rgba(t.get('purple', '#a78bfa'), 0.16)}, stop:1 {panel});
        border-radius: 16px;
        border: 1px solid {_rgba(t.get('purple', '#a78bfa'), 0.5)};
    }}
    QFrame#min_inner_error {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {_rgba(red, 0.14)}, stop:1 {panel2});
        border-radius: 16px;
        border: 1px solid {_rgba(red, 0.55)};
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
    QFrame#live_creations {{
        background: {panel};
        border-left: 1px solid {line};
    }}
    QFrame#insight_rail {{
        background: transparent;
        border: none;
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
        width: 7px;
        background: transparent;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 {line}, stop:1 {accent});
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {accent};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QStatusBar {{
        border-top: 1px solid {line};
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {panel2}, stop:1 {panel});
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
    accent2 = t.get("accent2", accent)
    fam = organic_family_css()
    return f"""
    QFrame#insight_rail {{
        background: transparent;
        border: none;
    }}
    QLabel#section_title {{
        font-family: {fam};
        color: {accent2};
        font-size: {chrome_px(10)}px;
        font-weight: 700;
        letter-spacing: 0.08em;
        padding: 2px 0 4px 0;
        background: transparent;
    }}
    QFrame#insight_sep {{
        background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 transparent, stop:0.2 {_rgba(accent, 0.35)},
            stop:0.5 {accent}, stop:0.8 {_rgba(accent, 0.35)}, stop:1 transparent);
        max-height: 1px;
        min-height: 1px;
        border: none;
    }}
    QFrame#model_status_card {{
        background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 {_rgba(_shade_hex(panel2, 0.55), 0.92)}, stop:1 {_rgba(_shade_hex(panel, 0.45), 0.88)});
        border: 1px solid {_rgba(line, 0.4)};
        border-radius: 10px;
        margin: 1px 0;
    }}
    QFrame#model_status_card[active="true"] {{
        border-color: {_rgba(accent, 0.45)};
        background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 {_rgba(accent, 0.10)}, stop:1 {_rgba(_shade_hex(panel2, 0.5), 0.9)});
    }}
    QFrame#npu_monitor_card,
    QFrame#freq_badge {{
        background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
            stop:0 {_shade_hex(panel2, 0.62)}, stop:1 {_shade_hex(panel, 0.42)});
        border: 1px solid {_rgba(accent, 0.28)};
        border-radius: 14px;
    }}
    QFrame#insight_rail QLabel {{
        font-family: {fam};
        color: {ink};
        background: transparent;
    }}
    QProgressBar {{
        background: {panel};
        border: 1px solid {_rgba(line, 0.5)};
        border-radius: 6px;
        max-height: 8px;
    }}
    QProgressBar::chunk {{
        background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 {accent}, stop:0.5 {accent2}, stop:1 {accent});
        border-radius: 5px;
    }}
    """
