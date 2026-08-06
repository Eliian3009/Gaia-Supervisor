#!/usr/bin/env python3
"""Capture les écrans Gaia-Opal pour le tutoriel (docs/tuto/screenshots/)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "tuto" / "screenshots"

os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _save(widget, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    widget.grab().save(str(path))
    print(f"  → {path.name} ({path.stat().st_size // 1024} KB)")
    return path


def capture_novice_widget(app) -> None:
    from ui.novice_home import NoviceHome

    w = NoviceHome()
    w.resize(1200, 720)
    w.show()
    app.processEvents()

    w._add_bubble("user", "Crée une image d'un coucher de soleil sur la mer")
    w._add_bubble("thought", "Vous voulez créer une image — je lance la génération.")
    w._add_bubble(
        "agent",
        "C'est fait ! Votre image a été créée. Vous la trouverez dans vos dossiers Gaia.",
    )
    app.processEvents()
    _save(w, "02-mode-simple-conversation.png")

    w.stop()


def capture_full_window(app) -> None:
    from core.ui_mode import MODE_EXPERT, MODE_NOVICE, set_ui_mode
    from gaia_opal import GaiaOpalWindow

    set_ui_mode(MODE_NOVICE)
    win = GaiaOpalWindow(app)
    win.resize(1280, 800)
    win.show()
    app.processEvents()
    _save(win, "01-fenetre-mode-simple.png")

    cube = win.panels.currentWidget()
    if hasattr(cube, "_home") and hasattr(cube._home, "_auto_toggle"):
        cube._home._auto_toggle.setChecked(True)
        app.processEvents()
    elif hasattr(cube, "_auto_toggle"):
        cube._auto_toggle.setChecked(True)
        app.processEvents()
    _save(win, "03-mode-simple-autopilot.png")

    win.set_ui_mode(MODE_EXPERT)
    app.processEvents()
    _save(win, "04-fenetre-mode-expert.png")

    win.switch_app_by_id("network")
    app.processEvents()
    _save(win, "05-mode-expert-reseau.png")

    win.switch_app_by_id("agenda")
    app.processEvents()
    _save(win, "06-mode-expert-agenda.png")


def main() -> int:
    from PyQt6.QtWidgets import QApplication

    print(f"Captures → {OUT}")
    app = QApplication([])
    capture_novice_widget(app)
    capture_full_window(app)
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
