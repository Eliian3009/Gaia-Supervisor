#!/usr/bin/env python3
"""Capture un screenshot par module Gaia-Opal (21 apps).

Sortie : docs/validation/screenshots/{app_id}.png
         docs/validation/screenshots/index.html (galerie)
"""
from __future__ import annotations

import html
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "validation" / "screenshots"

os.environ.setdefault("GAIA_BASE", str(ROOT))
os.environ.setdefault("GAIA_SIM", "1")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _save(widget, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    pix = widget.grab()
    if pix.isNull():
        raise RuntimeError(f"grab() null pour {name}")
    pix.save(str(path))
    kb = path.stat().st_size // 1024
    print(f"  → {path.name} ({kb} KB)")
    return path


def capture_novice(app) -> list[tuple[str, Path]]:
    from ui.novice_home import NoviceHome

    paths: list[tuple[str, Path]] = []
    w = NoviceHome()
    w.resize(1280, 800)
    w.show()
    app.processEvents()
    paths.append(("cube", _save(w, "cube.png")))

    # Ambiance voix & images
    from core.companion_vibes import get_vibe

    vibe = get_vibe("voice_image")
    if vibe:
        w._set_vibe(vibe)
        app.processEvents()
    paths.append(("cube_voice_image", _save(w, "cube-voice-image.png")))
    w.stop()
    return paths


def capture_expert_modules(app) -> list[tuple[str, Path]]:
    from core.ui_mode import MODE_EXPERT, set_ui_mode
    from gaia_opal import GaiaOpalWindow

    set_ui_mode(MODE_EXPERT)
    win = GaiaOpalWindow(app)
    win.resize(1400, 860)
    win.show()
    app.processEvents()

    paths: list[tuple[str, Path]] = []
    from apps.registry import list_apps

    for spec in list_apps():
        if spec.app_id == "cube":
            continue
        win.switch_app_by_id(spec.app_id)
        app.processEvents()
        # Laisser le layout se stabiliser
        for _ in range(3):
            app.processEvents()
        fname = f"{spec.app_id}.png"
        paths.append((spec.app_id, _save(win, fname)))

    paths.append(("expert_overview", _save(win, "00-expert-chat.png")))
    win.switch_app_by_id("chat")
    app.processEvents()
    return paths


def write_gallery(captures: list[tuple[str, Path]]) -> Path:
    from apps.registry import get_app

    rows: list[str] = []
    for app_id, path in captures:
        app = get_app(app_id.split("_")[0]) if app_id != "expert_overview" else get_app("chat")
        title = app.title if app else app_id
        rows.append(
            f'<div class="card"><img src="{html.escape(path.name)}" alt="{html.escape(app_id)}"/>'
            f"<strong>{html.escape(title)}</strong><span>{html.escape(app_id)}</span></div>"
        )
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    doc = f"""<!DOCTYPE html>
<html lang="fr"><head>
<meta charset="utf-8"/>
<title>Gaia-Opal — Validation modules</title>
<style>
  body {{ background:#0e0805; color:#faf0e4; font-family:system-ui,sans-serif; margin:1rem; }}
  h1 {{ color:#f09040; }}
  p.meta {{ color:#d4a882; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); gap:1rem; }}
  .card {{ background:rgba(38,22,16,.85); border:1px solid rgba(240,144,64,.22); border-radius:10px; padding:0.5rem; }}
  .card img {{ width:100%; border-radius:6px; }}
  .card span {{ color:#d4a882; font-size:0.75rem; display:block; }}
  .card strong {{ color:#ffc070; }}
</style></head><body>
<h1>Validation modules — {len(captures)} captures</h1>
<p class="meta">Généré {ts} · Gaia-Opal v1.2 · thème Orange Rouille</p>
<div class="grid">{''.join(rows)}</div>
</body></html>"""
    index = OUT / "index.html"
    index.write_text(doc, encoding="utf-8")
    print(f"Galerie → {index}")
    return index


def main() -> int:
    try:
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        print("PyQt6 requis pour les captures", file=sys.stderr)
        return 1

    print(f"Captures modules → {OUT}")
    app = QApplication([])
    captures: list[tuple[str, Path]] = []
    captures.extend(capture_novice(app))
    captures.extend(capture_expert_modules(app))
    write_gallery(captures)
    print(f"OK — {len(captures)} images")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
