#!/usr/bin/env python3
"""Capture les 5 concepts UI appliqués dans Gaia-Opal."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("GAIA_SIM", "1")
os.environ["GAIA_BASE"] = tempfile.mkdtemp(prefix="gaia-concepts-")

OUT = Path("/opt/cursor/artifacts/ui-concepts")
OUT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    from PyQt6.QtWidgets import QApplication

    import gaia_opal
    from core.ui_concept import CONCEPT_SLUGS
    from scripts.skin_interface_unifiee import get_concept

    app = QApplication.instance() or QApplication([])
    win = gaia_opal.GaiaOpalWindow(app)
    win.set_ui_mode("expert")
    app.processEvents()
    for attr in ("_st_timer", "_pulse_timer"):
        t = getattr(win, attr, None)
        if t:
            t.stop()

    saved = []
    for slug in CONCEPT_SLUGS:
        win.expert_shell.apply_ui_concept(slug, persist=False)
        app.processEvents()
        c = get_concept(slug)
        name = f"{CONCEPT_SLUGS.index(slug) + 1:02d}-{slug}"
        pix = win.expert_shell._chrome.grab()
        dest = OUT / f"{name}.png"
        pix.save(str(dest))
        saved.append((c.title if c else slug, dest))
        print(f"  {c.title if c else slug} → {dest}")

    win.close()
    print(f"\n{len(saved)} concepts capturés dans {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
