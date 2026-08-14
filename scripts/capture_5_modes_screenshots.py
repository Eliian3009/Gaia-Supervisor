#!/usr/bin/env python3
"""Capture un screenshot par concept UI (5 modes)."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "docs" / "validation" / "screenshots" / "5-modes"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(REPO))
os.environ.setdefault("GAIA_BASE", str(REPO))
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("GAIA_FORCE_UI_MODE", "expert")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import bootstrap  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from core.ui_skin import list_concepts  # noqa: E402
from gaia_opal import GaiaOpalWindow  # noqa: E402


def main() -> int:
    app = QApplication([])
    win = GaiaOpalWindow(app, kernel_status={"kernel": "sim", "degraded": False})
    win.resize(1400, 860)
    win.show()
    app.processEvents()
    paths = []
    for i, concept in enumerate(list_concepts(), 1):
        win.expert_shell.apply_skin(concept.slug)
        app.processEvents()
        time.sleep(0.15)
        path = OUT / f"{i:02d}-{concept.slug}.png"
        ok = win.grab().toImage().save(str(path))
        print(f"{'OK' if ok else 'FAIL'} {path}")
        paths.append(path)
    print(f"COUNT={len(paths)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
