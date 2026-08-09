#!/usr/bin/env python3
"""Captures PNG de l'interface minimaliste Gaia-Opal (offscreen)."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "docs" / "validation" / "screenshots" / "minimal-ui"
OUT.mkdir(parents=True, exist_ok=True)

sys.path[:0] = [str(REPO), str(REPO / "core"), str(REPO / "modules"), str(REPO / "kernel")]
os.environ.setdefault("GAIA_BASE", str(REPO))
os.environ.setdefault("GAIA_NET_BACKEND", "sim")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import bootstrap  # noqa: E402
from PyQt6.QtCore import QTimer  # noqa: E402
from PyQt6.QtGui import QImage  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from gaia_opal import GaiaOpalWindow  # noqa: E402
from core.ui_mode import MODE_NOVICE, set_ui_mode  # noqa: E402


def _save(widget, name: str) -> Path:
    widget.repaint()
    img: QImage = widget.grab().toImage()
    path = OUT / name
    ok = img.save(str(path))
    print(f"{'OK' if ok else 'FAIL'} {path} ({img.width()}x{img.height()})")
    return path


def main() -> int:
    set_ui_mode(MODE_NOVICE)
    app = QApplication([])
    win = GaiaOpalWindow(app, kernel_status={"kernel": "sim", "degraded": False})
    win.resize(1280, 800)
    win.show()
    app.processEvents()
    time.sleep(0.4)

    cube = win.panels.widget(0)
    shell = getattr(cube, "_home", None) if cube else None

    paths = []
    paths.append(_save(win, "01-minimal-accueil.png"))

    if shell is not None:
        shell.apply_theme()
        app.processEvents()
        paths.append(_save(shell, "02-minimal-chat-shell.png"))

        # Ouvrir centre d'intelligence
        if hasattr(shell, "_btn_knowledge"):
            shell._btn_knowledge.setChecked(True)
            shell._toggle_knowledge()
            app.processEvents()
            time.sleep(0.2)
            paths.append(_save(win, "03-minimal-centre-intelligence.png"))
            shell._btn_knowledge.setChecked(False)
            shell._toggle_knowledge()

        # Simuler une conversation
        if hasattr(shell, "_add_bubble"):
            shell._add_bubble("user", "Scanne le wifi et cherche dans le savoir cluster RJ45")
            shell._add_bubble("agent", "Scan Wi-Fi OK — 5 réseaux détectés.\n\n**Savoir Gaia** — 2 résultats pour «cluster RJ45»")
            shell._add_bubble("tool", "**wifi_scan**\n5 réseaux SIM")
            app.processEvents()
            paths.append(_save(win, "04-minimal-conversation.png"))

        # Agent Savoir sélectionné
        if hasattr(shell, "_on_agent_chip"):
            shell._on_agent_chip("knowledge")
            shell._agent_buttons["knowledge"].setChecked(True)
            app.processEvents()
            paths.append(_save(win, "05-minimal-agent-savoir.png"))

    print(f"CAPTURE_DIR={OUT}")
    print(f"COUNT={len(paths)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
