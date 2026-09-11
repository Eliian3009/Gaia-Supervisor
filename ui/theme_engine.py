"""ui/theme_engine.py — Moteur de thèmes (application QSS + palette)."""
from __future__ import annotations

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor

from ui.theme_definitions import THEMES, THEME_NAMES, THEME_DEFAULT
from ui.card_styles import sync_from_theme
from ui.qss_qt import sanitize_qt_qss

_current_theme_name = THEME_DEFAULT


def _qt_color(value: str) -> str:
    """Qt Style Sheets : rgba() alpha 0-255, pas 0-1."""
    return sanitize_qt_qss(str(value).strip())


def get_t():
    """Retourne le dict de thème courant."""
    return THEMES.get(_current_theme_name, THEMES[THEME_DEFAULT])


def set_theme(name):
    """Change le thème courant (si existe)."""
    global _current_theme_name
    if name in THEMES:
        _current_theme_name = name


def apply_theme_opal(app_or_widget, theme_name=None):
    """Applique le thème (QSS + palette) à un QApplication ou QWidget."""
    global _current_theme_name
    if theme_name and theme_name in THEMES:
        _current_theme_name = theme_name
    t = get_t()

    mono = t.get("mono", False)
    wasteland = bool(t.get("wasteland") or t.get("leather"))
    minimal = bool(t.get("minimal"))
    glass = bool(t.get("glass"))
    from ui.ui_typography import organic_family_css

    font_fam = "'Consolas','Courier New',monospace" if mono else organic_family_css()
    if glass:
        border_style = "border:1px solid #131315; border-radius:16px;"
        soft_border = "border:1px solid #1e1e22; border-radius:12px;"
    elif minimal:
        border_style = "border:1px solid {line}; border-radius:12px;"
        soft_border = "border:1px solid {line}; border-radius:10px;"
    elif mono or wasteland:
        border_style = "border:2px inset {line}; border-radius:3px;"
        soft_border = "border:2px inset {line}; border-radius:3px;"
    else:
        border_style = "border:1px solid {line}; border-radius:6px;"
        soft_border = "border:1px solid {line}; border-radius:6px;"
    bs = border_style.format(line=t['line']) if '{line}' in border_style else border_style
    sb = soft_border.format(line=t['line']) if '{line}' in soft_border else soft_border

    canvas_bg = ""
    if t.get("wasteland") or t.get("leather"):
        try:
            from ui.card_styles import canvas_background_qss
            canvas_bg = canvas_background_qss(t)
        except Exception:
            canvas_bg = f"background:{t['bg']};"

    qss = f"""
    QMainWindow {{ background:{t['bg']}; }}
    QDialog, QMessageBox {{ background:{t['bg']}; }}
    QWidget {{ background:transparent; color:{t['ink']}; font-family:{font_fam}; font-size:13px; }}
    QWidget#gaia_canvas {{ {canvas_bg or f"background:{t['bg']};"} }}
    QStackedWidget#panels {{ background: transparent; }}
    QSplitter {{ background: transparent; }}
    QFrame, QSplitter::handle {{ background:transparent; }}
    QFrame#monitorstack {{ background:{_qt_color(t['monitor_bg'])}; border:2px inset {t['monitor_border']}; border-radius:6px; }}
    QLabel {{ color:{t['ink']}; background:transparent; font-size:13px; }}
    QLabel#title, QLabel#sidebarTitle {{ font-size:18px; font-weight:700; color:{t['ink']}; }}
    QLabel#muted {{ color:{t['muted']}; font-size:12px; }}
    QLabel#dim {{ color:{t['dim']}; font-size:11px; }}
    QLabel#group_label {{ color:{t['muted']}; font-size:10px; font-weight:600; letter-spacing:1px; padding:2px 0; }}
    QLabel#video_label {{ background:{t['bg']}; {sb} color:{t['muted']};
                         font-family:'Consolas','Courier New',monospace; font-size:12px; }}
    QLabel#live_ok {{ color:{t['green']}; font-weight:600; }}
    QFrame#group_sep {{ color:{t['line']}; max-height:2px; }}
    QPushButton {{ background:{t['panel2']}; color:{t['ink']}; {bs}
                  padding:10px 18px; font-size:13px; text-align:left; font-weight:500; border-radius:8px; }}
    QPushButton:hover {{ background:{t['sel']}; border-color:{t['accent']}; }}
    QPushButton:pressed {{ background:{t['sel']}; }}
    QPushButton:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton:disabled {{ color:{t['dim']}; background:{t['panel']}; border-color:{t['line']}; }}
    QPushButton#bar_btn {{ background:transparent; {bs}
                          padding:8px; font-size:16px; min-width:38px; min-height:38px; border-radius:8px; }}
    QPushButton#bar_btn:hover {{ background:{t['sel']}; }}
    QPushButton#bar_btn:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton#primary {{ background:{t['accent']}; color:{t['on_accent']}; font-weight:600; border:none; border-radius:8px; padding:10px 20px; }}
    QPushButton#primary:hover {{ background:{t['accent2']}; }}
    QPushButton#primary:disabled {{ background:{t['panel2']}; color:{t['dim']}; border:none; }}
    QPushButton#accentButton {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {t['accent']},stop:1 {t['accent2']}); color:{t['on_accent']}; font-weight:600; border:none; border-radius:8px; padding:12px 22px; font-size:13px; }}
    QPushButton#accentButton:hover {{ background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {t['accent2']},stop:1 {t['accent']}); }}
    QComboBox {{ background:{t['panel2']}; color:{t['ink']}; {bs} padding:8px 12px; font-size:12px; }}
    QComboBox::drop-down {{ border:none; width:24px; }}
    QComboBox QAbstractItemView {{ background:{t['panel2']}; color:{t['ink']};
        {sb} selection-background-color:{t['sel']}; selection-color:{t['accent']}; }}
    QCheckBox {{ color:{t['ink']}; spacing:6px; font-size:12px; background:transparent; }}
    QCheckBox::indicator {{ width:16px; height:16px; {sb} background:{t['panel2']}; }}
    QCheckBox::indicator:checked {{ background:{t['accent']}; border-color:{t['accent']}; }}
    QListWidget {{ background:{t['panel2']}; {bs}
                  outline:none; font-family:'Consolas','Courier New',monospace; font-size:12px; }}
    QListWidget::item {{ background:transparent; color:{t['muted']}; padding:4px 8px; }}
    QListWidget::item:hover {{ background:{t['sel']}; color:{t['ink']}; }}
    QListWidget::item:selected {{ background:{t['sel']}; color:{t['accent']}; }}
    QLineEdit {{ background:{t['panel2']}; color:{t['ink']}; {bs}
                padding:10px 14px; font-size:13px; font-family:{font_fam}; border-radius:8px; }}
    QTextEdit {{ background:{t['panel2']}; color:{t['ink']}; {bs} padding:10px;
                font-family:'Consolas','Courier New',monospace; font-size:13px; border-radius:8px; }}
    QTextEdit#term_out {{ background:{t['bg']}; color:{t['green']}; {sb} padding:8px;
                         font-family:'Consolas','Courier New',monospace; font-size:12px; }}
    QProgressBar {{ border:1px solid {t['line']}; border-radius:6px;
                    background:{t['panel2']}; color:{t['ink']}; font-size:10px; }}
    QProgressBar::chunk {{ background:{t['accent']}; border-radius:5px; }}
    QScrollArea {{ border:none; background:transparent; }}
    QScrollBar:vertical {{ width:6px; background:{t['bar']}; }}
    QScrollBar::handle:vertical {{ background:{t['line']}; border-radius:3px; min-height:20px; }}
    QScrollBar:horizontal {{ height:6px; background:{t['bar']}; }}
    QScrollBar::handle:horizontal {{ background:{t['line']}; border-radius:3px; min-width:20px; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height:0; width:0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background:none; }}
    QStatusBar {{ background:{t['panel']}; color:{t['dim']}; font-size:11px;
                 border-top:1px solid {t['line']}; font-family:'Consolas',monospace; }}
    QToolTip {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['accent']};
               padding:4px 6px; font-size:11px; }}
    QMenu {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']}; }}
    QMenu::item:selected {{ background:{t['sel']}; color:{t['accent']}; }}
    QSplitter::handle:horizontal {{ background:{t['line']}; width:1px; }}
    """

    if minimal:
        try:
            from ui.minimal_qss import minimal_global_qss, minimal_shell_qss
            qss += minimal_global_qss(t) + minimal_shell_qss(t)
        except Exception:
            pass

    if isinstance(app_or_widget, QApplication):
        app_or_widget.setStyle("Fusion")
        p = QPalette()
        p.setColor(QPalette.ColorRole.Window, QColor(t['bg']))
        p.setColor(QPalette.ColorRole.WindowText, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Base, QColor(t['panel']))
        p.setColor(QPalette.ColorRole.AlternateBase, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.Text, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Button, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.ButtonText, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Highlight, QColor(t['accent']))
        p.setColor(QPalette.ColorRole.HighlightedText, QColor(t['on_accent']))
        p.setColor(QPalette.ColorRole.Link, QColor(t['accent']))
        p.setColor(QPalette.ColorRole.ToolTipBase, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.ToolTipText, QColor(t['ink']))
        app_or_widget.setPalette(p)
    app_or_widget.setStyleSheet(sanitize_qt_qss(qss))
    try:
        sync_from_theme(t)
    except Exception:
        pass
    return t
