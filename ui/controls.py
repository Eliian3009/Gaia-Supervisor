"""Contrôles UI Gaia-Opal — switch mode, toggles, styles partagés."""
from __future__ import annotations

from PyQt6.QtWidgets import QWidget

from ui.mode_switch import ModeSwitch
from ui.toggle_switch import ToggleSwitch
from ui.themes import get_t


def _tokens() -> dict:
    return get_t()


def novice_interactive_qss() -> str:
    """Styles boutons mode simple — alignés sur la pile de surfaces Wasteland."""
    t = _tokens()
    bg, panel, panel2 = t["bg"], t["panel"], t["panel2"]
    line, accent, accent2 = t["line"], t["accent"], t["accent2"]
    ink, muted, on_accent = t["ink"], t["muted"], t.get("on_accent", "#1a0c06")
    sel = t.get("sel", panel2)
    wasteland = bool(t.get("wasteland") or t.get("leather"))

    if wasteland:
        from ui.card_styles import glass_layer

        bar_bg = glass_layer("bar")
        input_bg = glass_layer("input")
        chip_bg = glass_layer("card")
        media_bg = glass_layer("shell")
        col_bg = "background: transparent;"
        line_soft = f"rgba({int(line[1:3],16)},{int(line[3:5],16)},{int(line[5:7],16)},0.85)"
    else:
        bar_bg = panel
        input_bg = panel2
        chip_bg = panel2
        media_bg = panel
        col_bg = f"background: {bg};"
        line_soft = line

    radius = "6px" if wasteland else "20px"
    border = f"2px inset {line}" if wasteland else f"1px solid {line}"

    bubble_agent = glass_layer("bubble") if wasteland else "#2a1808"
    bubble_user = glass_layer("card") if wasteland else "#3d2818"
    bubble_thought = glass_layer("card") if wasteland else panel2

    return f"""
        QWidget#novice_root, QWidget#novice_chat_col {{ {col_bg} }}
        QFrame#novice_header {{
            background: {bar_bg};
            border-bottom: 1px solid {line_soft};
        }}
        QFrame#novice_quick_bar {{
            background: {bar_bg};
            border-bottom: 1px solid {line_soft};
        }}
        QFrame#novice_input {{
            background: {bar_bg};
            border-top: 1px solid {line_soft};
        }}
        QScrollArea#novice_vibe_scroll {{
            background: transparent;
            border-bottom: 1px solid {line_soft};
        }}
        QLineEdit {{
            background: {input_bg};
            color: {ink};
            border: {border};
            border-radius: {radius};
            padding: 8px 16px;
            font-size: 13px;
            selection-background-color: {accent2};
        }}
        QLineEdit:focus {{
            border-color: {accent};
        }}
        QPushButton#send_btn:disabled {{
            background: {chip_bg};
            color: {muted};
        }}
        QPushButton#chip {{
            background: {chip_bg};
            color: {muted};
            border: 1px solid {line_soft};
            border-radius: 18px;
            padding: 6px 14px;
            font-size: 11px;
        }}
        QPushButton#chip:hover {{
            border-color: {accent};
            color: {accent};
        }}
        QPushButton#vibe {{
            background: {chip_bg};
            color: {muted};
            border: 1px solid {line_soft};
            border-radius: 16px;
            padding: 4px 10px;
            font-size: 10px;
        }}
        QPushButton#vibe:hover {{
            border-color: {accent};
            color: {accent};
        }}
        QPushButton#vibe:checked {{
            background: {sel};
            color: {accent};
            border-color: {accent2};
            font-weight: 600;
        }}
        QPushButton#quick_mod {{
            background: transparent;
            color: {muted};
            border: 1px solid transparent;
            border-radius: 14px;
            padding: 3px 10px;
            font-size: 10px;
        }}
        QPushButton#quick_mod:hover {{
            border-color: {line};
            color: {accent};
        }}
        QFrame#media_bar {{ background: {media_bg}; border-left: 1px solid {line_soft}; }}
        QFrame#bubble_inner_agent {{
            background: {bubble_agent};
            border-radius: 14px;
            border: 1px solid {accent};
        }}
        QFrame#bubble_inner_user {{
            background: {bubble_user};
            border-radius: 14px;
            border: 1px solid {line_soft};
        }}
        QFrame#bubble_inner_thought {{
            background: {bubble_thought};
            border-radius: 14px;
            border-left: 3px solid {muted};
        }}
    """
