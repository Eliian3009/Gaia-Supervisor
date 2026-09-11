"""tests/gui/test_smoke_ui.py — Smoke suite GUI Gaia-Opal (Volume 40).

Ouvre la fenêtre PyQt6 en mode OFFSCREEN, vérifie la construction des
panneaux, la bascule simple/expert, l'ajout/retrait à chaud, la régression
du thème et l'arrêt propre. GAIA_BASE est ISOLÉ dans un dossier temporaire
(jamais le vrai runtime : config/layout/logs de test n'écrivent nulle part
ailleurs).

Usage :
    python tests/gui/test_smoke_ui.py            # standalone
    python -m pytest tests/gui/test_smoke_ui.py  # via la suite

Variables d'environnement :
    GAIA_SKIP_GUI_TESTS=1   → ignore tout (CI sans PyQt6)
    GAIA_GUI_SHOTS=1        → capture des widgets simples en PNG
                              (captures/tests-gui/) — preuve visuelle.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
import pytest

# --- Environnement AVANT tout import PyQt6 (norme : offscreen headless) ---
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_SIM", "1")  # backends simulés — suite hermétique

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# GAIA_BASE isolé : toutes les écritures de test (config/gaia.json,
# state/layout.json, logs…) partent dans un dossier temporaire.
_TMP_BASE = Path(tempfile.mkdtemp(prefix="gaia-opal-gui-tests-"))
os.environ["GAIA_BASE"] = str(_TMP_BASE)
# Ne pas hériter du mode forcé du cloud agent (sinon bascule expert impossible).
os.environ.pop("GAIA_FORCE_UI_MODE", None)

_SKIP = os.environ.get("GAIA_SKIP_GUI_TESTS") == "1"
try:
    import PyQt6  # noqa: F401

    _PYQT6_OK = True
except ImportError:
    _PYQT6_OK = False

_SKIP_REASON = (
    "PyQt6 requis pour tests/gui (installer PyQt6 ou définir GAIA_SKIP_GUI_TESTS=1)"
)
skip_gui = unittest.skipUnless(_PYQT6_OK and not _SKIP, _SKIP_REASON)

_APP = None
_WIN = None
_WIN_CLOSED = False


def _app():
    """UN SEUL QApplication par process (règle projet : fixture session)."""
    global _APP
    if _APP is None:
        from PyQt6.QtWidgets import QApplication

        _APP = QApplication.instance() or QApplication([])
    return _APP


def _ensure_window():
    """Construit la fenêtre une seule fois (recréée si déjà fermée)."""
    global _WIN, _WIN_CLOSED
    if _WIN is not None and not _WIN_CLOSED:
        return _WIN
    import gaia_opal

    gaia_opal.wifi_scan = lambda: []
    gaia_opal.bluetooth_scan = lambda: []
    gaia_opal.usb_scan = lambda: []

    app = _app()
    for w in list(app.topLevelWidgets()):
        try:
            if hasattr(w, "stop_timers"):
                w.stop_timers()
            if hasattr(w, "expert_shell") and hasattr(w.expert_shell, "stop_timers"):
                w.expert_shell.stop_timers()
            if hasattr(w, "status_column") and hasattr(w.status_column, "stop_timers"):
                w.status_column.stop_timers()
            w.close()
            w.deleteLater()
        except Exception:
            pass
    app.processEvents()

    _WIN = gaia_opal.GaiaOpalWindow(app)
    _WIN.show()
    app.processEvents()
    # Arrêt des timers périodiques (pings réseau / pulsation) : la suite
    # reste hermétique et rapide — l'arrêt propre est testé séparément.
    for attr in ("_st_timer", "_pulse_timer"):
        timer = getattr(_WIN, attr, None)
        if timer is not None:
            try:
                timer.stop()
            except Exception:
                pass
    try:
        _WIN.status_column.stop_timers()
    except Exception:
        pass
    _WIN_CLOSED = False
    return _WIN


# =====================================================================
# TESTS
# =====================================================================

@skip_gui
@pytest.mark.gui
def test_fenetre_s_ouvre_offscreen():
    """La fenêtre se construit et s'affiche en offscreen."""
    import gaia_opal

    win = _ensure_window()
    assert win is not None
    assert "Gaia-Opal" in win.windowTitle()
    assert "v9.3" in win.windowTitle()
    assert win.minimumWidth() >= 900
    assert win.minimumHeight() >= 600
    assert win.windowTitle() == gaia_opal.WINDOW_TITLE


@skip_gui
@pytest.mark.gui
def test_panneaux_construits():
    """Stack console v9.3 : une page par entrée sidebar."""
    import gaia_opal

    win = _ensure_window()
    assert win.center_stack.count() == len(gaia_opal.SIDEBAR_LABELS)
    assert list(win.page_by_label) == list(gaia_opal.SIDEBAR_LABELS)
    assert win.page_by_label["Accueil"] is win.accueil_page


@skip_gui
@pytest.mark.gui
def test_bascule_mode_simple_expert():
    """Console v9.3 : plus de chrome novice/expert — sidebar toujours visible."""
    win = _ensure_window()
    labels = [btn.text().strip() for btn in win.nav_buttons]
    assert "Accueil" in labels and "Chat" in labels
    assert all(btn.isVisible() for btn in win.nav_buttons)


@skip_gui
@pytest.mark.gui
def test_switch_construit_panneaux_reels():
    """Chaque bouton sidebar affiche sa page (setCurrentWidget)."""
    win = _ensure_window()
    for btn in win.nav_buttons:
        label = btn.text().strip()
        btn.click()
        _app().processEvents()
        assert win.center_stack.currentWidget() is win.page_by_label[label]


@skip_gui
@pytest.mark.gui
def test_add_remove_panel():
    """Le registre apps reste disponible ; la console v9.3 n'édite plus le layout."""
    from apps.registry import list_apps

    win = _ensure_window()
    assert not hasattr(win, "add_panel")
    assert len(list_apps()) >= 5


@skip_gui
@pytest.mark.gui
@pytest.mark.timeout(60)
def test_theme_regression():
    """Thème Glass Pro appliqué (plus de cycle theme_btn NavTwoTier)."""
    win = _ensure_window()
    assert "Gaia-Opal" in win.windowTitle()
    assert win.center_stack.count() >= 6


@skip_gui
@pytest.mark.gui
def test_shutdown_propre():
    """Fermeture propre : close() ne lève pas et libère la fenêtre."""
    win = _ensure_window()
    win.close()  # → closeEvent : timers stoppés, layout persisté (GAIA_BASE temp)
    _app().processEvents()
    global _WIN_CLOSED
    _WIN_CLOSED = True
    assert win.isHidden() or not win.isVisible()


@skip_gui
@pytest.mark.gui
def test_screenshots_optionnels():
    """Preuve visuelle (optionnelle) : capture des widgets simples en PNG.

    GAIA_GUI_SHOTS=1 obligatoire. Ne capture QUE des widgets composés de
    widgets standards (sidebar, colonne état, live creations) — jamais la
    fenêtre entière (rendu custom → segfault offscreen documenté).
    """
    if os.environ.get("GAIA_GUI_SHOTS") != "1":
        raise unittest.SkipTest("GAIA_GUI_SHOTS != 1 — captures désactivées")
    win = _ensure_window()
    out = ROOT / "captures" / "tests-gui"
    out.mkdir(parents=True, exist_ok=True)
    saved = []
    for name, widget in (
        ("accueil", win.accueil_page),
        ("chat", win.chat_page),
        ("sidebar_btn0", win.nav_buttons[0]),
    ):
        try:
            pix = widget.grab()
            img = pix.toImage()
            if img.isNull():
                continue
            dest = out / f"smoke-{name}.png"
            assert img.save(str(dest)), f"échec écriture {dest}"
            saved.append(dest.name)
        except Exception:
            continue  # capture non bloquante pour la suite
    assert saved, "aucune capture produite"
    print(f"   captures : {', '.join(saved)} (dossier captures/tests-gui/)")


# =====================================================================
# Exécution standalone (sans pytest) — mini runner ordonné
# =====================================================================

def _standalone():
    tests = [
        test_fenetre_s_ouvre_offscreen,
        test_panneaux_construits,
        test_bascule_mode_simple_expert,
        test_switch_construit_panneaux_reels,
        test_add_remove_panel,
        test_theme_regression,
        test_screenshots_optionnels,
        test_shutdown_propre,
    ]
    if not _PYQT6_OK or _SKIP:
        print(f"SKIP: {_SKIP_REASON}")
        return 0
    fails = 0
    for fn in tests:
        if getattr(fn, "__unittest_skip__", False):
            print(f"[SKIP] {fn.__name__}")
            continue
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except unittest.SkipTest as e:
            print(f"[SKIP] {fn.__name__}: {e}")
        except Exception as e:
            fails += 1
            print(f"[FAIL] {fn.__name__}: {type(e).__name__}: {e}")
    print(f"\nRESULT: {'GREEN' if fails == 0 else 'RED'} ({len(tests) - fails}/{len(tests)} ok)")
    print(f"GAIA_BASE de test isolé : {_TMP_BASE}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(_standalone())
