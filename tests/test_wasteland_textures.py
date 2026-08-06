"""Tests textures Wasteland."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_generate_wasteland_textures():
    from ui.widgets.wasteland_textures import ensure_textures, generate_wasteland_set

    paths = generate_wasteland_set(size=128)
    for key in ("master", "bg", "hell"):
        assert key in paths
        assert Path(paths[key]).is_file()
        assert Path(paths[key]).stat().st_size > 100

    paths2 = ensure_textures(
        {
            "bg": "#120a06",
            "panel": "#1c100a",
            "panel2": "#2a1810",
            "accent": "#e87830",
            "red": "#d94a28",
            "line": "#5c3820",
        }
    )
    assert paths2["master"]
    assert paths2["bg"] == paths2["master"]


def test_orange_rouille_has_wasteland_flag():
    from ui.themes import THEMES

    t = THEMES["Orange Rouille"]
    assert t.get("wasteland") is True
