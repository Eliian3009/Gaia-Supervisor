"""ui/accessibility_qss.py — Accessibilité : zoom police + focus visible."""
from __future__ import annotations

from ui.theme import THEME, _fs


def access_qss(t: dict | None = None) -> str:
    """V37 — surcouche accessibilité : zoom police + focus visible (AA)."""
    if t is None:
        from ui.theme import sync
        sync()
        t = THEME
    accent = t["accent"]
    focus = (
        "QPushButton:focus, QComboBox:focus, QCheckBox:focus, QListWidget:focus, "
        f"QLineEdit:focus, QTextEdit:focus {{ border: 2px solid {accent}; }}"
        f"QPushButton:focus, QListWidget:focus {{ outline: 2px solid {accent}; outline-offset: 1px; }}"
    )
    return f"""
QWidget {{ font-size: {_fs(12, t)}; }}
QLabel#title {{ font-size: {_fs(15, t)}; }}
QLabel#muted {{ font-size: {_fs(12, t)}; }}
QLabel#dim {{ font-size: {_fs(11, t)}; }}
QLabel#group_label {{ font-size: {_fs(9, t)}; }}
QPushButton {{ font-size: {_fs(12, t)}; }}
QPushButton#bar_btn {{ font-size: {_fs(16, t)}; }}
QComboBox {{ font-size: {_fs(12, t)}; }}
QCheckBox {{ font-size: {_fs(12, t)}; }}
QListWidget {{ font-size: {_fs(12, t)}; }}
QLineEdit {{ font-size: {_fs(12, t)}; }}
QTextEdit {{ font-size: {_fs(12, t)}; }}
QProgressBar {{ font-size: {_fs(10, t)}; }}
QStatusBar {{ font-size: {_fs(11, t)}; }}
QToolTip {{ font-size: {_fs(11, t)}; }}
QMenu {{ font-size: {_fs(12, t)}; }}
{focus}
"""
