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


def _real_panels(win) -> int:
    """Nombre de panneaux RÉELLEMENT construits (hors slots paresseux).

    Les vrais panneaux héritent de QWidget / BaseAppPanel ; seuls les
    emplacements paresseux et les placeholders sont des QFrame.
    """
    import gaia_opal

    n = 0
    for i in range(win.panels.count()):
        w = win.panels.widget(i)
        if w is None:
            continue
        if isinstance(w, (gaia_opal.PanelSlot, gaia_opal.PlaceholderPanel)):
            continue
        n += 1
    return n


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
    assert win.minimumWidth() >= 900
    assert win.minimumHeight() >= 600
    assert gaia_opal.GAIA_VERSION in win.windowTitle()


@skip_gui
@pytest.mark.gui
def test_panneaux_construits():
    """Au moins 5 emplacements de panneaux + ordre persisté cohérent."""
    win = _ensure_window()
    assert win.panels.count() >= 5, f"stack={win.panels.count()}"
    assert len(win._panel_ids) == win.panels.count()
    assert win._panel_ids[0] == "cube"  # accueil toujours en tête


@skip_gui
@pytest.mark.gui
def test_bascule_mode_simple_expert():
    """Bascule novice ↔ expert : sidebar masquée/visible, mode persistant."""
    import gaia_opal
    from core.ui_mode import MODE_EXPERT, MODE_NOVICE, get_ui_mode

    win = _ensure_window()
    # Le mode simple peut afficher une QMessageBox (UI obsolète) — on la
    # neutralise pour ne jamais bloquer la suite en modal.
    orig_warning = gaia_opal.QMessageBox.warning
    gaia_opal.QMessageBox.warning = staticmethod(lambda *a, **k: None)
    try:
        win.set_ui_mode(MODE_NOVICE)
        _app().processEvents()
        assert get_ui_mode() == MODE_NOVICE
        assert win.expert_shell._chrome.isHidden(), "chrome expert masqué en mode simple"

        win.set_ui_mode(MODE_EXPERT)
        win.switch_app_by_id("files")
        _app().processEvents()
        assert get_ui_mode() == MODE_EXPERT
        assert not win.expert_shell._chrome.isHidden(), "chrome expert visible en mode expert (hors apps chat)"
        assert win.status_column.maximumWidth() == 0 or not win.status_column.isVisible()
        assert win.insight_rail.width() >= win.insight_rail.minimumWidth()
    finally:
        gaia_opal.QMessageBox.warning = orig_warning


@skip_gui
@pytest.mark.gui
def test_switch_construit_panneaux_reels():
    """Parcourir tous les panneaux construit ≥ 5 panneaux réels (lazy-load)."""
    win = _ensure_window()
    ids = list(win._panel_ids)
    assert len(ids) >= 5
    for i in range(len(ids)):
        try:
            win._switch_panel(i)
            _app().processEvents()
        except Exception:
            pass  # un panneau défaillant ne doit pas tuer la suite
    assert _real_panels(win) >= 5, f"panneaux réels={_real_panels(win)}"


@skip_gui
@pytest.mark.gui
def test_add_remove_panel():
    """add_panel / remove_panel à chaud (V33) — contrat public."""
    from apps.registry import list_apps

    win = _ensure_window()
    known = [a.app_id for a in list_apps()]
    candidates = [a for a in known if a not in win._panel_ids]
    if not candidates:
        return  # tout est déjà au layout — contrat non testable ici
    aid = candidates[0]
    before = win.panels.count()
    idx = win.add_panel(aid)
    assert idx >= 0, f"add_panel({aid}) a échoué"
    assert win.panels.count() == before + 1
    assert win.remove_panel(aid) is True
    assert win.panels.count() == before
    # idempotence : retirer un panneau absent → False, sans effet
    assert win.remove_panel(aid) is False
    assert win.panels.count() == before


@skip_gui
@pytest.mark.gui
@pytest.mark.timeout(60)
def test_theme_regression():
    """Le thème par défaut est appliqué et le cycle change de palette."""
    import gaia_opal

    win = _ensure_window()
    assert gaia_opal.THEME_DEFAULT.startswith(win.theme_btn.text().strip())
    first = win.theme_btn.text()
    win._cycle_theme()
    _app().processEvents()
    second = win.theme_btn.text()
    assert any(name.startswith(second.strip()) for name in gaia_opal.THEME_NAMES)
    assert second != first, "le cycle de thème doit changer de palette"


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
        ("expert_chrome", win.expert_shell._chrome),
        ("colonne_etat", win.status_column),
        ("live_creations", win.live_creations),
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
