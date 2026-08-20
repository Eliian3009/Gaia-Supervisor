"""Runtime contract for the Copper Console global palette."""
from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QWidget

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _app() -> QApplication:
    return QApplication.instance() or QApplication([])


def test_copper_console_is_the_default_wasteland_canvas_theme():
    """Removing the default palette or its canvas-only texture flag breaks startup."""
    from ui.themes import THEME_DEFAULT, THEMES

    assert THEME_DEFAULT == "Copper Console"
    assert THEMES[THEME_DEFAULT]["wasteland"] is True
    assert THEMES[THEME_DEFAULT]["minimal"] is True


def test_runtime_qss_uses_the_active_palette_for_fields_controls_and_focus():
    """A token-bypassing runtime stylesheet breaks hot theme switching."""
    from ui.themes import THEMES, apply_theme_opal

    app = _app()
    widget = QWidget()
    active = apply_theme_opal(widget, "Copper Console")
    qss = widget.styleSheet()

    assert f"QLineEdit {{ background:{active['panel2']}" in qss
    assert f"QPushButton {{ background:{active['panel2']}" in qss
    assert f"border: 2px solid {active['accent']}" in qss

    switched = apply_theme_opal(widget, "Gaia Crystal")
    switched_qss = widget.styleSheet()
    assert switched["accent"] in switched_qss
    assert active["accent"] not in switched_qss

    app.processEvents()


def test_build_qss_stays_compatible_with_runtime_rules():
    """Divergent build and runtime QSS would desynchronise shared controls."""
    from ui.theme import build_qss, sync
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    tokens = sync(THEMES["Copper Console"])
    qss = build_qss(tokens)

    assert f"QLineEdit {{ background:{tokens['surface']}" in qss
    assert f"QPushButton {{ background:{tokens['surface']}" in qss
    assert f"border: 2px solid {tokens['accent']}" in qss


def test_build_qss_honors_supplied_tokens_without_switching_active_theme():
    """Ignoring an explicit token mapping leaks the active palette into previews."""
    from ui.theme import THEME, build_qss, sync
    from ui.themes import THEMES, get_t, set_theme

    set_theme("Gaia Crystal")
    sync()
    copper = THEMES["Copper Console"]
    copper_tokens = dict(THEME)
    copper_tokens.update({
        "bg": copper["bg"],
        "bg_alt": copper["panel"],
        "surface": copper["panel2"],
        "border": copper["line"],
        "accent": copper["accent"],
        "accent_hover": copper["accent2"],
        "accent_dim": copper["dim"],
        "fg": copper["ink"],
        "fg_muted": copper["muted"],
        "fg_dim": copper["dim"],
        "on_accent": copper["on_accent"],
        "success": copper["green"],
        "warning": copper["gold"],
        "danger": copper["red"],
        "selection": copper["sel"],
    })

    qss = build_qss(copper_tokens)

    assert f"QLineEdit {{ background:{copper['panel2']}" in qss
    assert f"border: 2px solid {copper['accent']}" in qss
    assert get_t()["name"] == "Gaia Crystal"
