"""Qt Style Sheets : alpha rgba 0–255 (pas 0–1 CSS)."""
from __future__ import annotations


def test_sanitize_converts_css_float_alpha():
    from ui.qss_qt import sanitize_qt_qss

    out = sanitize_qt_qss("QFrame { background: rgba(24, 24, 27, 0.92); }")
    compact = out.replace(" ", "")
    assert "rgba(24,24,27,235)" in compact


def test_sanitize_keeps_byte_alpha():
    from ui.qss_qt import sanitize_qt_qss

    out = sanitize_qt_qss("background: rgba(212,149,106,38);")
    compact = out.replace(" ", "")
    assert "rgba(212,149,106,38)" in compact


def test_hex_helper_emits_byte_alpha():
    from ui.qss_qt import qt_rgba_from_hex

    assert qt_rgba_from_hex("#d4956a", 0.15) == "rgba(212,149,106,38)"
    assert qt_rgba_from_hex("#ffffff", 1) == "rgba(255,255,255,255)"


def test_card_and_copper_qss_have_no_css_float_alpha():
    from ui.card_qss import _rebuild_card_qss
    from ui.card_styles import copper_console_qss, glassmorphism_qss
    import re

    blob = _rebuild_card_qss() + copper_console_qss() + glassmorphism_qss()
    floats = re.findall(
        r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*0\.\d+\s*\)",
        blob,
    )
    assert floats == [], floats


def test_ensure_ui_fonts_safe_without_qapplication():
    """Linux/offscreen : pas de SIGABRT si QFontDatabase est appelé trop tôt."""
    from PyQt6.QtWidgets import QApplication
    from ui.ui_typography import ensure_ui_fonts

    assert QApplication.instance() is None
    fam = ensure_ui_fonts()
    assert isinstance(fam, str) and fam


def test_minimal_shell_qss_has_no_template_placeholders():
    from ui.minimal_qss import minimal_shell_qss, minimal_global_qss
    import re

    qss = minimal_shell_qss() + minimal_global_qss()
    leftovers = re.findall(r"\{[a-zA-Z_][a-zA-Z0-9_]*\}", qss)
    assert leftovers == [], leftovers
    assert "1px solid {line}" not in qss
