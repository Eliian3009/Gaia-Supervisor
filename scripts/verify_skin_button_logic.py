#!/usr/bin/env python3
"""Vérifie la cohérence logique des boutons skin (sélection, signaux, layout)."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
os.environ.setdefault("GAIA_BASE", str(REPO))
os.environ.setdefault("GAIA_SIM", "1")
os.environ["GAIA_FORCE_UI_MODE"] = "expert"

import bootstrap  # noqa: E402
from PyQt6.QtCore import QTimer  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from core.gaia_common import CONFIG_PATH  # noqa: E402
from core.ui_skin import get_concept, list_concepts  # noqa: E402
from gaia_opal import GaiaOpalWindow  # noqa: E402

LAYOUT_MATRIX = {
    "chat-first": (True, 42, 42, False),
    "hub-tuiles": (True, 42, 42, False),
    "rail-contextuel": (True, 42, 42, False),
    "onglets-recherche": (True, 42, 42, False),
    "flux-unique": (True, 42, 42, False),
}


def check(win: GaiaOpalWindow, slug: str) -> tuple[bool, str]:
    shell = win.expert_shell
    sel = shell.skin_selector
    btn = sel._buttons.get(slug)
    if btn is None:
        return False, "bouton absent"

    # Partir d'un autre skin pour garantir l'émission du signal au clic
    primer = "rail-contextuel" if slug != "rail-contextuel" else "hub-tuiles"
    from ui.skin_layouts import apply_skin_layout

    sel.select_skin(primer, emit=False)
    apply_skin_layout(shell, primer)

    signals: list[str] = []
    sel.skin_changed.connect(lambda s: signals.append(f"selector:{s}"))
    shell.skin_changed.connect(lambda s: signals.append(f"shell:{s}"))

    btn.click()
    QApplication.processEvents()
    time.sleep(0.1)

    if sel.get_selected_slug() != slug:
        return False, f"sélection={sel.get_selected_slug()}"
    checked = [s for s, b in sel._buttons.items() if b.isChecked()]
    if checked != [slug]:
        return False, f"exclusive={checked}"

    mod_vis, mod_h, rail_h, combo_vis = LAYOUT_MATRIX[slug]
    if shell.module_bar.isVisible() != mod_vis:
        return False, f"module_bar={shell.module_bar.isVisible()}"
    if shell.module_bar.minimumHeight() != mod_h:
        return False, f"module_h={shell.module_bar.minimumHeight()}"
    if shell.agent_rail.minimumHeight() != rail_h:
        return False, f"rail_h={shell.agent_rail.minimumHeight()}"
    if shell.header.agent_combo.isVisible() != combo_vis:
        return False, f"combo={shell.header.agent_combo.isVisible()}"

    variant = get_concept(slug)
    from ui.insight_mount import accent_hex

    if accent_hex() not in shell._stage_host.styleSheet():
        return False, "accent stage absent"

    saved = json.loads(CONFIG_PATH.read_text(encoding="utf-8")).get("ui_skin")
    if saved != slug:
        return False, f"config={saved}"

    if f"selector:{slug}" not in signals or f"shell:{slug}" not in signals:
        return False, f"signaux={signals}"

    msg = win.statusBar().currentMessage()
    if variant and variant.title not in msg and "Accent" not in msg:
        return False, f"status={msg!r}"

    # P0-2 : revenir sur un module non-chat pour que le chrome reste visible
    win.switch_app_by_id("files")
    QApplication.processEvents()

    # Re-clic : pas de nouveau signal
    signals.clear()
    btn.click()
    QApplication.processEvents()
    if signals:
        return False, f"reclick signaux={signals}"

    return True, "ok"


def main() -> int:
    app = QApplication([])
    win = GaiaOpalWindow(app, kernel_status={"kernel": "sim"})
    win.resize(1400, 860)
    win.show()
    app.processEvents()
    time.sleep(0.5)
    # Chrome expert masqué sur apps chat (P0-2) — tester les themes hors chat
    win.switch_app_by_id("files")
    app.processEvents()
    time.sleep(0.2)

    failures: list[str] = []
    for concept in list_concepts():
        ok, detail = check(win, concept.slug)
        print(f"{'OK' if ok else 'FAIL'} {concept.slug}: {detail}")
        if not ok:
            failures.append(f"{concept.slug}: {detail}")

    QTimer.singleShot(100, app.quit)
    app.exec()

    if failures:
        print(f"ECHEC {len(failures)}/{len(list_concepts())}")
        return 1
    print(f"PASS {len(list_concepts())}/{len(list_concepts())} boutons cohérents")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
