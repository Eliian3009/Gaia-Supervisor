"""ui/premium.py — Thème premium unifié pour Gaia-Opal.

Style cuivre/noir avec glassmorphism, animations et micro-interactions.
Inspiré du design mobile premium.
"""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QFontDatabase
from PyQt6.QtWidgets import QApplication

# ─── Palette Cuivre/Noir Premium ──────────────────────────────────────────────

COLORS = {
    # Backgrounds
    "bg": "#080808",
    "bg_elevated": "#111111",
    "panel": "#161616",
    "panel_hover": "#1c1c1c",
    "panel_active": "#222222",
    
    # Text
    "ink": "#f0f0f0",
    "ink_secondary": "#a0a0a0",
    "muted": "#666666",
    "dim": "#444444",
    
    # Accent (cuivre)
    "accent": "#d4956a",
    "accent_hover": "#e0a87c",
    "accent_pressed": "#c87533",
    "accent_glow": "rgba(212, 149, 106, 0.3)",
    "accent_subtle": "rgba(212, 149, 106, 0.1)",
    
    # Status
    "ok": "#34d399",
    "ok_subtle": "rgba(52, 211, 153, 0.1)",
    "warn": "#fbbf24",
    "warn_subtle": "rgba(251, 191, 36, 0.1)",
    "err": "#f87171",
    "err_subtle": "rgba(248, 113, 113, 0.1)",
    
    # Borders
    "border": "rgba(255, 255, 255, 0.06)",
    "border_hover": "rgba(255, 255, 255, 0.1)",
    "border_accent": "rgba(212, 149, 106, 0.3)",
}

# ─── QSS Premium ──────────────────────────────────────────────────────────────

PREMIUM_QSS = """
/* ═══════════════════════════════════════════════════════════════════════════
   GAIA-OPAL PREMIUM THEME — Cuivre/Noir
   ═══════════════════════════════════════════════════════════════════════════ */

/* --- Reset & Base --- */
* {{
    background-color: transparent;
    color: {ink};
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    font-size: 13px;
    outline: none;
}}

QWidget {{
    background-color: {bg};
}}

/* --- Scrollbars --- */
QScrollBar:vertical {{
    background: {bg};
    width: 6px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background: {border};
    border-radius: 3px;
    min-height: 20px;
}}

QScrollBar::handle:vertical:hover {{
    background: {border_hover};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar:horizontal {{
    background: {bg};
    height: 6px;
    margin: 0;
}}

QScrollBar::handle:horizontal {{
    background: {border};
    border-radius: 3px;
    min-width: 20px;
}}

/* --- Buttons --- */
QPushButton {{
    background-color: {panel};
    border: 1px solid {border};
    border-radius: 8px;
    padding: 10px 20px;
    color: {ink};
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: {panel_hover};
    border-color: {border_hover};
}}

QPushButton:pressed {{
    background-color: {panel_active};
    border-color: {accent};
}}

QPushButton#accentButton {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {accent_pressed}, stop:1 {accent});
    border: none;
    color: white;
    font-weight: 600;
}}

QPushButton#accentButton:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {accent}, stop:1 {accent_hover});
}}

QPushButton#iconButton {{
    background-color: {panel};
    border: 1px solid {border};
    border-radius: 8px;
    padding: 8px;
    font-size: 16px;
}}

QPushButton#iconButton:hover {{
    background-color: {accent_subtle};
    border-color: {border_accent};
}}

/* --- Labels --- */
QLabel {{
    color: {ink};
    background: transparent;
}}

QLabel#title {{
    font-size: 24px;
    font-weight: 700;
    color: {ink};
}}

QLabel#subtitle {{
    font-size: 14px;
    color: {ink_secondary};
}}

QLabel#sectionTitle {{
    font-size: 12px;
    font-weight: 600;
    color: {ink_secondary};
    text-transform: uppercase;
    letter-spacing: 0.8px;
}}

QLabel#muted {{
    color: {muted};
}}

QLabel#accent {{
    color: {accent};
}}

/* --- Cards / Frames --- */
QFrame#card {{
    background-color: {panel};
    border: 1px solid {border};
    border-radius: 14px;
}}

QFrame#card:hover {{
    border-color: {border_hover};
}}

QFrame#cardAccent {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {panel}, stop:1 {accent_subtle});
    border: 1px solid {border_accent};
    border-radius: 14px;
}}

QFrame#header {{
    background-color: {bg_elevated};
    border-bottom: 1px solid {border};
}}

/* --- Inputs --- */
QLineEdit, QTextEdit {{
    background-color: {bg_elevated};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 12px 16px;
    color: {ink};
    selection-background-color: {accent};
}}

QLineEdit:focus, QTextEdit:focus {{
    border-color: {accent};
}}

QLineEdit::placeholder, QTextEdit::placeholder {{
    color: {muted};
}}

/* --- ComboBox --- */
QComboBox {{
    background-color: {bg_elevated};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 12px 16px;
    color: {ink};
    min-width: 100px;
}}

QComboBox:hover {{
    border-color: {border_hover};
}}

QComboBox::drop-down {{
    border: none;
    width: 30px;
}}

QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {muted};
}}

QComboBox QAbstractItemView {{
    background-color: {panel};
    border: 1px solid {border};
    border-radius: 8px;
    padding: 4px;
    selection-background-color: {accent_subtle};
    selection-color: {accent};
}}

/* --- Sliders --- */
QSlider::groove:horizontal {{
    background: {border};
    height: 4px;
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background: {accent};
    width: 16px;
    height: 16px;
    border-radius: 8px;
    margin: -6px 0;
}}

QSlider::sub-page:horizontal {{
    background: {accent};
    border-radius: 2px;
}}

/* --- Progress Bars --- */
QProgressBar {{
    background: {border};
    border-radius: 4px;
    text-align: center;
    color: {ink};
    font-size: 11px;
    font-weight: 600;
}}

QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {accent_pressed}, stop:1 {accent});
    border-radius: 4px;
}}

/* --- Tabs --- */
QTabWidget::pane {{
    border: none;
    background: {bg};
}}

QTabBar::tab {{
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 12px 20px;
    color: {muted};
    font-weight: 500;
}}

QTabBar::tab:hover {{
    color: {ink_secondary};
}}

QTabBar::tab:selected {{
    color: {accent};
    border-bottom-color: {accent};
}}

/* --- Scroll Areas --- */
QScrollArea {{
    border: none;
    background: transparent;
}}

/* --- Menu --- */
QMenu {{
    background-color: {panel};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 8px;
}}

QMenu::item {{
    background: transparent;
    padding: 10px 20px;
    border-radius: 6px;
    color: {ink};
}}

QMenu::item:selected {{
    background-color: {accent_subtle};
    color: {accent};
}}

QMenu::separator {{
    height: 1px;
    background: {border};
    margin: 4px 0;
}}

/* --- Status indicators --- */
QLabel#statusOnline {{
    color: {ok};
    font-weight: 600;
}}

QLabel#statusOffline {{
    color: {err};
    font-weight: 600;
}}

QLabel#statusWarning {{
    color: {warn};
    font-weight: 600;
}}

/* --- Badges --- */
QLabel#badge {{
    background-color: {accent_subtle};
    color: {accent};
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 600;
}}

QLabel#badgeOk {{
    background-color: {ok_subtle};
    color: {ok};
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 600;
}}

QLabel#badgeWarn {{
    background-color: {warn_subtle};
    color: {warn};
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 600;
}}

/* --- List Widgets --- */
QListWidget {{
    background: {panel};
    border: 1px solid {border};
    border-radius: 12px;
}}

QListWidget::item {{
    padding: 12px 16px;
    border-bottom: 1px solid {border};
}}

QListWidget::item:hover {{
    background: {panel_hover};
}}

QListWidget::item:selected {{
    background: {accent_subtle};
    color: {accent};
}}

/* --- Group Boxes --- */
QGroupBox {{
    background: {panel};
    border: 1px solid {border};
    border-radius: 12px;
    margin-top: 12px;
    padding-top: 20px;
}}

QGroupBox::title {{
    color: {ink_secondary};
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 8px;
}}

/* --- Spin Boxes --- */
QSpinBox, QDoubleSpinBox {{
    background: {bg_elevated};
    border: 1px solid {border};
    border-radius: 8px;
    padding: 8px 12px;
    color: {ink};
}}

QSpinBox:focus, QDoubleSpinBox:focus {{
    border-color: {accent};
}}

/* --- Checkboxes & Radio --- */
QCheckBox, QRadioButton {{
    spacing: 8px;
    color: {ink};
}}

QCheckBox::indicator, QRadioButton::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid {border};
    background: {bg_elevated};
}}

QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    background: {accent};
    border-color: {accent};
}}

/* --- Tooltips --- */
QToolTip {{
    background: {panel};
    border: 1px solid {border_accent};
    border-radius: 8px;
    padding: 8px 12px;
    color: {ink};
}}

/* --- Splitter --- */
QSplitter::handle {{
    background: {border};
    width: 1px;
    height: 1px;
}}

QSplitter::handle:hover {{
    background: {accent};
}}

/* --- Status Bar --- */
QStatusBar {{
    background: {bg_elevated};
    border-top: 1px solid {border};
    color: {ink_secondary};
}}

/* --- Tool Bar --- */
QToolBar {{
    background: {bg_elevated};
    border-bottom: 1px solid {border};
    padding: 4px;
}}

/* --- Dock Widget --- */
QDockWidget {{
    background: {panel};
    border: 1px solid {border};
    border-radius: 12px;
}}

QDockWidget::title {{
    background: {bg_elevated};
    padding: 12px;
    border-bottom: 1px solid {border};
}}
""".format(**COLORS)


def apply_premium_theme(app: QApplication) -> None:
    """Apply the premium copper/black theme to the application."""
    # Set application font
    font = QFont("Inter", 10)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)
    
    # Apply QSS
    app.setStyleSheet(PREMIUM_QSS)
    
    # Set application metadata
    app.setApplicationName("Gaia-Opal")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Gaia-OS")
    
    # Set palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(COLORS["bg"]))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(COLORS["ink"]))
    palette.setColor(QPalette.ColorRole.Base, QColor(COLORS["bg_elevated"]))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(COLORS["panel"]))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(COLORS["panel"]))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(COLORS["ink"]))
    palette.setColor(QPalette.ColorRole.Text, QColor(COLORS["ink"]))
    palette.setColor(QPalette.ColorRole.Button, QColor(COLORS["panel"]))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(COLORS["ink"]))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(COLORS["accent"]))
    palette.setColor(QPalette.ColorRole.Link, QColor(COLORS["accent"]))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(COLORS["accent"]))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)


def get_color(name: str) -> str:
    """Get a color from the premium palette."""
    return COLORS.get(name, COLORS["ink"])


def get_qcolor(name: str) -> QColor:
    """Get a QColor from the premium palette."""
    return QColor(get_color(name))
