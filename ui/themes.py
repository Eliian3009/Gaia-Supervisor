"""ui/themes.py — Source UNIQUE des thèmes Gaia-Opal.

3 thèmes commutable à chaud : Claude Sepia, Gaia Crystal, Ga-ia Violet.
Norme : aucun autre fichier ne redéfinit THEMES ; tout importe depuis ici.
"""
from PyQt6.QtWidgets import QApplication, QStyle
from PyQt6.QtGui import QPalette, QColor


THEMES = {
    "Claude Sepia": {
        "name": "Claude Sepia",
        "desc": "Brun chaud, bleu doux",
        "bg":       "#1c1917",
        "panel":    "#171412",
        "panel2":   "#221c18",
        "line":     "#292524",
        "accent":   "#3b82f6",
        "accent2":  "#60a5fa",
        "ink":      "#e7e5e4",
        "muted":    "#a8a29e",
        "dim":      "#78716c",
        "sel":      "#44403c",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#d4a853",
        "purple":   "#9b6bff",
        "bar":      "#120e0c",
    },
    "Gaia Crystal": {
        "name": "Gaia Crystal",
        "desc": "Bleu profond, vert crystalin",
        "bg":       "#0a0e12",
        "panel":    "#141a20",
        "panel2":   "#1c2430",
        "line":     "#2a3548",
        "accent":   "#a8ffd0",
        "accent2":  "#6eaa8a",
        "ink":      "#e0e4e8",
        "muted":    "#8896a8",
        "dim":      "#5a6a7e",
        "sel":      "#1e2a3a",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#d4a853",
        "purple":   "#9b6bff",
        "bar":      "#06080c",
    },
    "Ga-ia Violet": {
        "name": "Ga-ia Violet",
        "desc": "Violet profond, mauve",
        "bg":       "#120c1a",
        "panel":    "#1a1225",
        "panel2":   "#261a36",
        "line":     "#332547",
        "accent":   "#c084fc",
        "accent2":  "#a855f7",
        "ink":      "#ece3f5",
        "muted":    "#a392b8",
        "dim":      "#7a6a92",
        "sel":      "#2e1f42",
        "green":    "#5fd38a",
        "red":      "#cf6b5a",
        "gold":     "#fbbf24",
        "purple":   "#c084fc",
        "bar":      "#0a0610",
    },
    "Gaia Retro 70": {
        "name": "Gaia Retro 70",
        "desc": "Orange fané, brun rouille, phosphore ambré 70/80",
        "bg":       "#1f140c",
        "panel":    "#2a1a10",
        "panel2":   "#36220f",
        "line":     "#4a2e16",
        "accent":   "#e8893a",
        "accent2":  "#f4a85c",
        "ink":      "#e8d4b8",
        "muted":    "#b8916a",
        "dim":      "#8a6646",
        "sel":      "#3d2614",
        "green":    "#9a7b3a",
        "red":      "#c85a32",
        "gold":     "#d99a4e",
        "purple":   "#a87a5a",
        "bar":      "#140c06",
        "mono":     True,
        "leather":  True,
    },
}

THEME_NAMES = list(THEMES.keys())
THEME_DEFAULT = "Gaia Retro 70"

_current_theme_name = THEME_DEFAULT


def get_t():
    """Retourne le dict de thème courant."""
    return THEMES.get(_current_theme_name, THEMES[THEME_DEFAULT])


def set_theme(name):
    """Change le thème courant (si existe)."""
    global _current_theme_name
    if name in THEMES:
        _current_theme_name = name


def apply_theme_opal(app_or_widget, theme_name=None):
    """Applique le thème (QSS + palette) à un QApplication ou QWidget.

    Retourne le dict de thème appliqué.
    """
    global _current_theme_name
    if theme_name and theme_name in THEMES:
        _current_theme_name = theme_name
    t = get_t()

    mono = t.get("mono", False)
    font_fam = "'Consolas','Courier New',monospace" if mono else "'Segoe UI',sans-serif"
    border_style = "border:2px inset #1a1c14; border-radius:2px;" if mono else "border:1px solid {line}; border-radius:6px;"

    # Texture vieux cuir (option thème)
    leather_bg = ""
    if t.get("leather"):
        try:
            from ui.widgets.leather import leather_path
            lp = leather_path()
            if lp:
                leather_bg = f"background-image: url({lp}); background-repeat: repeat; background-attachment: fixed;"
        except Exception:
            pass

    qss = f"""
    QMainWindow {{ background:{t['bg']}; {leather_bg} }}
    QWidget {{ background:{t['bg']}; color:{t['ink']}; font-family:{font_fam}; }}
    QFrame, QSplitter::handle {{ background:transparent; }}
    QFrame#sidepane {{ background:{t['panel']}; {leather_bg} border-right:2px inset {t['line']}; }}
    QFrame#activitybar {{ background:{t['bar']}; border-right:1px solid {t['line']}; }}
    QFrame#preview {{ background:{t['panel']}; border-left:2px inset {t['line']}; }}
    QLabel {{ color:{t['ink']}; background:transparent; }}
    QLabel#title {{ font-size:15px; font-weight:600; color:{t['ink']}; }}
    QLabel#muted {{ color:{t['muted']}; font-size:11px; }}
    QLabel#dim {{ color:{t['dim']}; font-size:10px; }}
    QPushButton {{ background:{t['panel2']}; color:{t['ink']}; {border_style}
                  padding:6px 10px; font-size:12px; text-align:left; }}
    QPushButton:hover {{ background:{t['sel']}; border-color:{t['accent']}; }}
    QPushButton:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton#bar_btn {{ background:transparent; {border_style}
                           padding:8px; font-size:18px; min-width:36px; min-height:36px; }}
    QPushButton#bar_btn:hover {{ background:{t['sel']}; }}
    QPushButton#bar_btn:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton#primary {{ background:{t['accent']}; color:{t['bg']}; font-weight:600; border:none; }}
    QPushButton#primary:hover {{ background:{t['accent2']}; }}
    QListWidget {{ background:{t['panel2']}; {border_style}
                  outline:none; font-family:'Consolas','Courier New',monospace; font-size:12px; }}
    QListWidget::item {{ background:transparent; color:{t['muted']}; padding:4px 8px; }}
    QListWidget::item:hover {{ background:{t['sel']}; color:{t['ink']}; }}
    QListWidget::item:selected {{ background:{t['sel']}; color:{t['accent']}; }}
    QLineEdit {{ background:{t['panel2']}; color:{t['ink']}; {border_style}
                padding:6px 10px; font-size:12px; font-family:{font_fam}; }}
    QTextEdit {{ background:{t['panel2']}; color:{t['ink']}; {border_style} padding:6px;
                font-family:'Consolas','Courier New',monospace; }}
    QScrollArea {{ border:none; background:transparent; }}
    QScrollBar:vertical {{ width:8px; background:{t['bar']}; }}
    QScrollBar::handle:vertical {{ background:{t['line']}; border-radius:2px; min-height:20px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
    QStatusBar {{ background:{t['panel']}; color:{t['dim']}; font-size:10px;
                 border-top:2px inset {t['line']}; font-family:'Consolas',monospace; }}
    QToolTip {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']}; }}
    """

    if isinstance(app_or_widget, QApplication):
        app_or_widget.setStyle(QStyle.StyleHint(0) if False else "Fusion")
        p = QPalette()
        p.setColor(QPalette.ColorRole.Window, QColor(t['bg']))
        p.setColor(QPalette.ColorRole.WindowText, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Base, QColor(t['panel']))
        p.setColor(QPalette.ColorRole.AlternateBase, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.Text, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Button, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.ButtonText, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Highlight, QColor(t['accent']))
        p.setColor(QPalette.ColorRole.HighlightedText, QColor(t['bg']))
        p.setColor(QPalette.ColorRole.Link, QColor(t['accent']))
        p.setColor(QPalette.ColorRole.ToolTipBase, QColor(t['panel2']))
        p.setColor(QPalette.ColorRole.ToolTipText, QColor(t['ink']))
        p.setColor(QPalette.ColorRole.Window, QColor(t['bar']))
        app_or_widget.setPalette(p)
    app_or_widget.setStyleSheet(qss)
    return t
