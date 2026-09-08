"""ui/minimal_qss_shell.py — QSS minimaliste pour le shell."""
from __future__ import annotations

from ui.ambient_paint import ambient_stage_qss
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
    gold = t.get("gold", accent)
    red = t.get("red", "#e06050")
    accent2 = t.get("accent2", accent)
    fam = organic_family_css()
    amb = ambient_stage_qss(t)

    return f"""
    {amb}
    QWidget#gaia_minimal_root {{ font-family: {fam}; }}
    QFrame#minimal_header, QFrame#minimal_agent_rail, QFrame#module_chip_bar, QFrame#skin_selector {{ background: transparent; border: none; }}
    QFrame#minimal_header {{ border-bottom: none; }}
    QFrame#minimal_agent_rail {{ border-bottom: none; }}
    QFrame#module_chip_bar {{ border-bottom: none; }}
    QScrollArea#suggestion_scroll {{ background: transparent; border: none; }}
    QLabel#minimal_brand {{ font-family: {fam}; font-size: {chrome_px(18)}px; font-weight: 600; letter-spacing: 0.2px; color: {ink}; }}
    QLabel#minimal_muted {{ font-family: {fam}; color: {muted}; font-size: {chrome_px(10)}px; }}
    QComboBox#agent_combo {{ font-family: {fam}; background: {panel2}; color: {ink}; border: 1px solid {line}; border-radius: 10px; padding: 3px 8px; min-height: 30px; font-size: {chrome_px(12)}px; }}
    QComboBox#agent_combo:hover {{ border-color: {accent}; }}
    QComboBox#agent_combo::drop-down {{ border: none; width: 22px; }}
    QScrollArea#minimal_chat_scroll {{ border: none; }}
    QScrollArea#suggestion_scroll {{ background: transparent; border: none; }}
    QPushButton#suggestion_chip, QPushButton#module_chip {{ background: transparent; border: none; }}
    QFrame#module_chip_bar {{ background: transparent; border: none; }}
    QFrame#gaia_expert_shell, QFrame#surface_stack {{ background: {bg}; }}
    QFrame#minimal_composer {{ border-top: 1px solid {line}; }}
    QLineEdit#minimal_input {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {panel2}, stop:1 {panel}); color: {ink}; border: 1px solid {_rgba(line, 0.85)}; border-radius: 14px; padding: 10px 14px; font-family: {fam}; font-size: {chrome_px(14)}px; }}
    QLineEdit#minimal_input:focus {{ border: 1px solid {accent}; background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {_rgba(accent, 0.12)}, stop:1 {panel}); }}
    QFrame#media_drawer {{ background: {panel}; border-top: 1px solid {{line}}; }}
    QPushButton#drawer_close {{ background: transparent; border: 1px solid {line}; border-radius: 8px; color: {muted}; }}
    QLabel#knowledge_stats {{ font-size: 10px; color: {muted}; padding: 6px 8px; background: {panel2}; border-radius: 8px; }}
    QFrame#min_inner_user {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 {_rgba(accent, 0.18)}, stop:1 {panel2}); border-radius: 16px; border: 1px solid {_rgba(accent, 0.45)}; }}
    QFrame#min_inner_agent {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {panel2}, stop:1 {panel}); border-radius: 16px; border: 1px solid {_rgba(line, 0.9)}; }}
    QFrame#min_inner_tool {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {_rgba(gold, 0.14)}, stop:1 {panel}); border-radius: 16px; border: 1px solid {_rgba(gold, 0.55)}; }}
    QFrame#min_inner_knowledge {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {_rgba(t.get('purple', '#a78bfa'), 0.16)}, stop:1 {panel}); border-radius: 16px; border: 1px solid {_rgba(t.get('purple', '#a78bfa'), 0.5)}; }}
    QFrame#min_inner_error {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {_rgba(red, 0.14)}, stop:1 {panel2}); border-radius: 16px; border: 1px solid {_rgba(red, 0.55)}; }}
    QFrame#min_inner_thought {{ background: transparent; border: none; }}
  """
