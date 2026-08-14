#!/usr/bin/env python3
"""Vérification réelle des 5 modes UI sur DISPLAY (clics + persistance)."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ART = Path("/opt/cursor/artifacts/screenshots/5-modes-real")
ART.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(REPO))
os.environ.setdefault("GAIA_BASE", str(REPO))
os.environ.setdefault("GAIA_SIM", "1")
os.environ["GAIA_FORCE_UI_MODE"] = "expert"

import bootstrap  # noqa: E402
from PyQt6.QtCore import QTimer  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from core.gaia_common import CONFIG_PATH  # noqa: E402
from core.ui_skin import list_concepts  # noqa: E402
from gaia_opal import GaiaOpalWindow  # noqa: E402

EXPECTED_MODULE_BAR = {
    "chat-first": False,
    "hub-tuiles": False,
    "rail-contextuel": True,
    "onglets-recherche": True,
    "flux-unique": True,
}


def _check_skin(win: GaiaOpalWindow, slug: str) -> tuple[bool, str]:
    shell = win.expert_shell
    selector = shell.skin_selector
    btn = selector._buttons.get(slug)
    if btn is None:
        return False, f"bouton manquant: {slug}"
    btn.click()
    QApplication.processEvents()
    time.sleep(0.2)

    if selector.get_selected_slug() != slug:
        return False, f"sélection={selector.get_selected_slug()} attendu={slug}"

    show = shell.module_bar.isVisible()
    exp = EXPECTED_MODULE_BAR[slug]
    if show != exp:
        return False, f"module_bar visible={show} attendu={exp}"

    saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8")).get("ui_skin")
    if saved != slug:
        return False, f"config ui_skin={saved} attendu={slug}"

    path = ART / f"real-{slug}.png"
    ok = win.grab().toImage().save(str(path))
    if not ok:
        return False, f"capture échouée: {path}"
    return True, str(path)


def main() -> int:
    app = QApplication([])
    win = GaiaOpalWindow(app, kernel_status={"kernel": "sim", "degraded": False})
    win.resize(1400, 860)
    win.show()
    app.processEvents()
    time.sleep(0.5)

    if not win.expert_shell.skin_selector.isVisible():
        print("FAIL skin_selector non visible en mode expert")
        return 1

    failures: list[str] = []
    for concept in list_concepts():
        ok, detail = _check_skin(win, concept.slug)
        status = "OK" if ok else "FAIL"
        print(f"{status} {concept.slug}: {detail}")
        if not ok:
            failures.append(f"{concept.slug}: {detail}")

    QTimer.singleShot(100, app.quit)
    app.exec()

    if failures:
        print(f"ECHEC {len(failures)}/5")
        return 1
    print("PASS 5/5 modes vérifiés (clic + module_bar + config + capture)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
