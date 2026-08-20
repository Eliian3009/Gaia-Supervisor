"""ui/themes.py — Source UNIQUE des thèmes Gaia-Opal.

Thèmes commutable à chaud. Défaut : **Copper Console** (Wasteland).
Norme : aucun autre fichier ne redéfinit THEMES ; tout importe depuis ici.
Norme couleur : TOUTE couleur de l'UI vit dans ce fichier (les panels ne
hardcodent jamais de hex — ils passent par get_t() ou par objectName + QSS).

Chaque thème expose aussi :
  on_accent       -> texte sur bouton primary (contraste WCAG)
  crt_phos/hi/plastic/off/on -> couleurs écrans CRT (widgets/crt.py)
  monitor_bg/border          -> fond/bordure overlay MonitorStack
  cat (travail/perso/urgent) -> couleurs catégories Agenda
"""
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor


THEMES = {
    "Claude Sepia": {
        "name": "Claude Sepia",
        "desc": "Brun chaud, bleu doux — contrastes renforcés",
        "bg":       "#1e1b18",
        "panel":    "#171412",
        "panel2":   "#262019",
        "line":     "#38322b",
        "accent":   "#5b9bff",
        "accent2":  "#7fb2ff",
        "ink":      "#f5f2ec",
        "muted":    "#b8b2a8",
        "dim":      "#948d82",
        "sel":      "#2e2821",
        "green":    "#6ee7a0",
        "red":      "#f07a63",
        "gold":     "#e5b95c",
        "purple":   "#b48cff",
        "bar":      "#12100d",
        "on_accent": "#0d1420",
        "crt_phos":    "#8a5a28",
        "crt_phos_hi": "#e8a04a",
        "crt_plastic": "#5a3a1e",
        "crt_off":     "#1a0f06",
        "crt_on":      "#2a1606",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#78000000",
        "monitor_bg":    "rgba(23,20,18,0.92)",
        "monitor_border": "#38322b",
        "cat": {"travail": "#5b9bff", "perso": "#6ee7a0", "urgent": "#f07a63"},
        "mono":     False,
        "leather":  False,
    },
    "Gaia Crystal": {
        "name": "Gaia Crystal",
        "desc": "Bleu profond, vert crystalin — contrastes renforcés",
        "bg":       "#0b1016",
        "panel":    "#111a22",
        "panel2":   "#1a2634",
        "line":     "#2c3a4d",
        "accent":   "#7dffc9",
        "accent2":  "#58c08d",
        "ink":      "#e8eef5",
        "muted":    "#9fb0c2",
        "dim":      "#7c8fa5",
        "sel":      "#1d2c3d",
        "green":    "#6ee7a0",
        "red":      "#f07a63",
        "gold":     "#e5b95c",
        "purple":   "#b48cff",
        "bar":      "#070b10",
        "on_accent": "#052018",
        "crt_phos":    "#2f7d5c",
        "crt_phos_hi": "#7dffc9",
        "crt_plastic": "#1f3d33",
        "crt_off":     "#081210",
        "crt_on":      "#0d2219",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#78000000",
        "monitor_bg":    "rgba(11,16,22,0.92)",
        "monitor_border": "#2c3a4d",
        "cat": {"travail": "#7dffc9", "perso": "#6ee7a0", "urgent": "#f07a63"},
        "mono":     False,
        "leather":  False,
    },
    "Ga-ia Violet": {
        "name": "Ga-ia Violet",
        "desc": "Violet profond, mauve — contrastes renforcés",
        "bg":       "#150e20",
        "panel":    "#1d1330",
        "panel2":   "#2a1c42",
        "line":     "#3a2a58",
        "accent":   "#d8a9ff",
        "accent2":  "#c084fc",
        "ink":      "#f2e9fb",
        "muted":    "#b9a8d0",
        "dim":      "#9683b0",
        "sel":      "#332250",
        "green":    "#6ee7a0",
        "red":      "#f07a63",
        "gold":     "#fbbf24",
        "purple":   "#d8a9ff",
        "bar":      "#0e0818",
        "on_accent": "#1c0f2e",
        "crt_phos":    "#6b3fa0",
        "crt_phos_hi": "#d8a9ff",
        "crt_plastic": "#3a2560",
        "crt_off":     "#150d20",
        "crt_on":      "#241436",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#78000000",
        "monitor_bg":    "rgba(21,14,32,0.92)",
        "monitor_border": "#3a2a58",
        "cat": {"travail": "#d8a9ff", "perso": "#6ee7a0", "urgent": "#f07a63"},
        "mono":     False,
        "leather":  False,
    },
    "Gaia Retro 70": {
        "name": "Gaia Retro 70",
        "desc": "Orange fané, brun rouille, phosphore ambré 70/80",
        "bg":       "#20150c",
        "panel":    "#2b1a10",
        "panel2":   "#3a2414",
        "line":     "#53331a",
        "accent":   "#ff9d45",
        "accent2":  "#ffb36b",
        "ink":      "#f0ddc0",
        "muted":    "#c4a380",
        "dim":      "#a3825f",
        "sel":      "#462a15",
        "green":    "#c9b458",
        "red":      "#ef6a3f",
        "gold":     "#f0a94f",
        "purple":   "#c8967a",
        "bar":      "#160d06",
        "on_accent": "#241203",
        "crt_phos":    "#8a5a28",
        "crt_phos_hi": "#e8893a",
        "crt_plastic": "#5a3a1e",
        "crt_off":     "#1a0f06",
        "crt_on":      "#2a1606",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#78000000",
        "monitor_bg":    "rgba(26,15,6,0.92)",
        "monitor_border": "#4a2e16",
        "cat": {"travail": "#e8b45a", "perso": "#c9b458", "urgent": "#ef6a3f"},
        "mono":     True,
        "leather":  True,
    },
    "Gaia Minimal": {
        "name": "Gaia Minimal",
        "desc": "Sombre épuré — chat-first, bordures fines (défaut v1.2)",
        "minimal": True,
        "bg":       "#0c0a09",
        "panel":    "#141210",
        "panel2":   "#1e1a18",
        "line":     "#2a2420",
        "accent":   "#c87840",
        "accent2":  "#e09050",
        "ink":      "#e8e0d8",
        "muted":    "#8a8078",
        "dim":      "#6a6258",
        "sel":      "#261e18",
        "green":    "#7dd3c0",
        "red":      "#e06050",
        "gold":     "#d4a040",
        "purple":   "#a78bfa",
        "bar":      "#0a0807",
        "on_accent": "#0c0a09",
        "crt_phos":    "#c87840",
        "crt_phos_hi": "#e09050",
        "crt_plastic": "#3a2a20",
        "crt_off":     "#0c0a09",
        "crt_on":      "#141210",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#78000000",
        "monitor_bg":    "rgba(12,10,9,0.94)",
        "monitor_border": "#2a2420",
        "cat": {"travail": "#c87840", "perso": "#7dd3c0", "urgent": "#e06050"},
        "mono":     False,
        "leather":  False,
    },
    "Copper Console": {
        "name": "Copper Console",
        "desc": "Console cuivre sombre — verre fumé et contours sculptés",
        "minimal": True,
        "bg":       "#100a07",
        "panel":    "#19110d",
        "panel2":   "#241811",
        "line":     "#6a4934",
        "accent":   "#d88a4c",
        "accent2":  "#f0b36e",
        "ink":      "#f7eadc",
        "muted":    "#c8a889",
        "dim":      "#94745d",
        "sel":      "#342117",
        "green":    "#b8c47a",
        "red":      "#d85b43",
        "gold":     "#e0a85c",
        "purple":   "#bb8b71",
        "bar":      "#0a0604",
        "on_accent": "#190d07",
        "crt_phos":    "#a96835",
        "crt_phos_hi": "#e7ab68",
        "crt_plastic": "#5b3822",
        "crt_off":     "#110904",
        "crt_on":      "#201209",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#88000000",
        "monitor_bg":    "rgba(25,17,13,0.94)",
        "monitor_border": "#6a4934",
        "cat": {"travail": "#d88a4c", "perso": "#b8c47a", "urgent": "#d85b43"},
        "mono":     False,
        "leather":  False,
        "wasteland": True,
        "texture_direction": 18.0,
    },
    "Orange Rouille": {
        "name": "Orange Rouille",
        "desc": "Wasteland premium — cuivre poli, ambre et rouille",
        "minimal": True,
        "bg":       "#0e0805",
        "panel":    "#181008",
        "panel2":   "#261610",
        "line":     "#6b4428",
        "accent":   "#f09040",
        "accent2":  "#ffc070",
        "ink":      "#faf0e4",
        "muted":    "#d4a882",
        "dim":      "#a07858",
        "sel":      "#3d2414",
        "green":    "#d4b85a",
        "red":      "#e85a30",
        "gold":     "#f0b848",
        "purple":   "#c88868",
        "bar":      "#0a0604",
        "on_accent": "#1a0c06",
        "crt_phos":    "#a85a20",
        "crt_phos_hi": "#f09030",
        "crt_plastic": "#6a3a18",
        "crt_off":     "#140a04",
        "crt_on":      "#241408",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#88000000",
        "monitor_bg":    "rgba(18,10,6,0.94)",
        "monitor_border": "#5c3820",
        "cat": {"travail": "#e87830", "perso": "#c9a84a", "urgent": "#d94a28"},
        "mono":     False,
        "leather":  True,
        "wasteland": True,
    },
    "Gaia Friendly": {
        "name": "Gaia Friendly",
        "desc": "Clair, contraste élevé (WCAG AA) — confort maximal",
        "bg":       "#f5f2ea",
        "panel":    "#ffffff",
        "panel2":   "#ece7db",
        "line":     "#c9c2b4",
        "accent":   "#1f6feb",
        "accent2":  "#3b82f6",
        "ink":      "#1f2933",
        "muted":    "#4b5563",
        "dim":      "#6b7280",
        "sel":      "#dbe7ff",
        "green":    "#15803d",
        "red":      "#b91c1c",
        "gold":     "#a16207",
        "purple":   "#6d28d9",
        "bar":      "#e9e4d8",
        "on_accent": "#ffffff",
        "crt_phos":    "#8a6d3b",
        "crt_phos_hi": "#b45309",
        "crt_plastic": "#8a6d3b",
        "crt_off":     "#efe9dd",
        "crt_on":      "#fdf6e3",
        "crt_scan":    "#28000000",
        "crt_burn": "#3C786446",
        "vignette": "#5A3C3228",
        "monitor_bg":    "rgba(255,255,255,0.94)",
        "monitor_border": "#c9c2b4",
        "cat": {"travail": "#1f6feb", "perso": "#15803d", "urgent": "#b91c1c"},
        "mono":     False,
        "leather":  False,
    },
    "Opal Pro": {
        "name": "Opal Pro",
        "desc": "Graphite moderne, accent teal",
        "bg":       "#0f1115",
        "panel":    "#171a20",
        "panel2":   "#20242c",
        "line":     "#2e333d",
        "accent":   "#4fd1c5",
        "accent2":  "#7de3da",
        "ink":      "#e8ecf1",
        "muted":    "#9aa4b2",
        "dim":      "#6b7686",
        "sel":      "#262b34",
        "green":    "#5fd38a",
        "red":      "#e06c6c",
        "gold":     "#e5c07b",
        "purple":   "#b48ead",
        "bar":      "#0a0c0f",
        "on_accent": "#062019",
        "crt_phos":    "#3fbfb4",
        "crt_phos_hi": "#7de3da",
        "crt_plastic": "#12302d",
        "crt_off":     "#060d0c",
        "crt_on":      "#0a1a18",
        "crt_scan":    "#5F000000",
        "crt_burn":    "#28000000",
        "vignette":    "#78000000",
        "monitor_bg":    "rgba(12,14,18,0.92)",
        "monitor_border": "#2e333d",
        "cat": {"travail": "#4fd1c5", "perso": "#5fd38a", "urgent": "#e06c6c"},
        "mono":     False,
        "leather":  False,
    },
    "Opal Light": {
        "name": "Opal Light",
        "desc": "Clair pro, teal profond",
        "bg":       "#f2f4f7",
        "panel":    "#ffffff",
        "panel2":   "#e9edf2",
        "line":     "#cfd6de",
        "accent":   "#0f766e",
        "accent2":  "#0d9488",
        "ink":      "#1c2129",
        "muted":    "#5a6472",
        "dim":      "#78828f",
        "sel":      "#dde5ec",
        "green":    "#15803d",
        "red":      "#c2392f",
        "gold":     "#a16207",
        "purple":   "#6d28d9",
        "bar":      "#e4e8ee",
        "on_accent": "#ffffff",
        "crt_phos":    "#0f766e",
        "crt_phos_hi": "#0d9488",
        "crt_plastic": "#94a3b8",
        "crt_off":     "#e2e8f0",
        "crt_on":      "#cbd5e1",
        "crt_scan":    "#20000000",
        "crt_burn":    "#10000000",
        "vignette":    "#30000000",
        "monitor_bg":    "rgba(255,255,255,0.92)",
        "monitor_border": "#cfd6de",
        "cat": {"travail": "#1d4ed8", "perso": "#15803d", "urgent": "#c2392f"},
        "mono":     False,
        "leather":  False,
    },
}

THEME_NAMES = list(THEMES.keys())
THEME_DEFAULT = "Copper Console"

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
    wasteland = bool(t.get("wasteland") or t.get("leather"))
    minimal = bool(t.get("minimal"))
    from ui.ui_typography import organic_family_css

    font_fam = "'Consolas','Courier New',monospace" if mono else organic_family_css()
    if minimal:
        border_style = "border:1px solid {line}; border-radius:12px;"
        soft_border = "border:1px solid {line}; border-radius:10px;"
    elif mono or wasteland:
        border_style = "border:2px inset {line}; border-radius:3px;"
        soft_border = "border:2px inset {line}; border-radius:3px;"
    else:
        border_style = "border:1px solid {line}; border-radius:6px;"
        soft_border = "border:1px solid {line}; border-radius:6px;"
    bs = border_style.format(line=t['line'])
    sb = soft_border.format(line=t['line'])

    # Textures Wasteland — une seule couche sur #gaia_canvas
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
    QWidget {{ background:transparent; color:{t['ink']}; font-family:{font_fam}; font-size:12px; }}
    QWidget#gaia_canvas {{ {canvas_bg or f"background:{t['bg']};"} }}
    QStackedWidget#panels {{ background: transparent; }}
    QSplitter {{ background: transparent; }}
    QFrame, QSplitter::handle {{ background:transparent; }}
    QFrame#monitorstack {{ background:{t['monitor_bg']}; border:2px inset {t['monitor_border']}; border-radius:6px; }}
    QLabel {{ color:{t['ink']}; background:transparent; }}
    QLabel#title {{ font-size:15px; font-weight:600; color:{t['ink']}; }}
    QLabel#muted {{ color:{t['muted']}; font-size:12px; }}
    QLabel#dim {{ color:{t['dim']}; font-size:11px; }}
    QLabel#group_label {{ color:{t['muted']}; font-size:9px; font-weight:600; letter-spacing:1px; padding:2px 0; }}
    QLabel#video_label {{ background:{t['bg']}; {sb} color:{t['muted']};
                         font-family:'Consolas','Courier New',monospace; font-size:13px; }}
    QLabel#live_ok {{ color:{t['green']}; font-weight:600; }}
    QFrame#group_sep {{ color:{t['line']}; max-height:2px; }}
    QPushButton {{ background:{t['panel2']}; color:{t['ink']}; {bs}
                  padding:6px 12px; font-size:12px; text-align:left; }}
    QPushButton:hover {{ background:{t['sel']}; border-color:{t['accent']}; }}
    QPushButton:pressed {{ background:{t['sel']}; }}
    QPushButton:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton:disabled {{ color:{t['dim']}; background:{t['panel']}; border-color:{t['line']}; }}
    QPushButton#bar_btn {{ background:transparent; {bs}
                          padding:8px; font-size:16px; min-width:38px; min-height:38px; }}
    QPushButton#bar_btn:hover {{ background:{t['sel']}; }}
    QPushButton#bar_btn:checked {{ background:{t['sel']}; color:{t['accent']}; }}
    QPushButton#primary {{ background:{t['accent']}; color:{t['on_accent']}; font-weight:600; border:none; }}
    QPushButton#primary:hover {{ background:{t['accent2']}; }}
    QPushButton#primary:disabled {{ background:{t['panel2']}; color:{t['dim']}; border:none; }}
    QComboBox {{ background:{t['panel2']}; color:{t['ink']}; {bs} padding:5px 8px; font-size:12px; }}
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
                padding:6px 10px; font-size:12px; font-family:{font_fam}; }}
    QTextEdit {{ background:{t['panel2']}; color:{t['ink']}; {bs} padding:6px;
                font-family:'Consolas','Courier New',monospace; }}
    QPushButton:focus, QComboBox:focus, QCheckBox:focus, QListWidget:focus,
    QLineEdit:focus, QTextEdit:focus {{ border: 2px solid {t['accent']}; }}
    QTextEdit#term_out {{ background:{t['bg']}; color:{t['green']}; {sb} padding:8px;
                         font-family:'Consolas','Courier New',monospace; font-size:12px; }}
    QProgressBar {{ border:1px solid {t['line']}; border-radius:6px;
                    background:{t['panel2']}; color:{t['ink']}; font-size:10px; }}
    QProgressBar::chunk {{ background:{t['accent']}; border-radius:5px; }}
    QScrollArea {{ border:none; background:transparent; }}
    QScrollBar:vertical {{ width:10px; background:{t['bar']}; }}
    QScrollBar::handle:vertical {{ background:{t['line']}; border-radius:5px; min-height:24px; }}
    QScrollBar:horizontal {{ height:10px; background:{t['bar']}; }}
    QScrollBar::handle:horizontal {{ background:{t['line']}; border-radius:5px; min-width:24px; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height:0; width:0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background:none; }}
    QStatusBar {{ background:{t['panel']}; color:{t['dim']}; font-size:11px;
                 border-top:2px inset {t['line']}; font-family:'Consolas',monospace; }}
    QToolTip {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['accent']};
               padding:4px 6px; font-size:11px; }}
    QMenu {{ background:{t['panel2']}; color:{t['ink']}; border:1px solid {t['line']}; }}
    QMenu::item:selected {{ background:{t['sel']}; color:{t['accent']}; }}
    QSplitter::handle:horizontal {{ background:{t['line']}; width:2px; }}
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
    app_or_widget.setStyleSheet(qss)
    try:
        from ui.card_styles import sync_from_theme

        sync_from_theme(t)
    except Exception:
        pass
    return t
