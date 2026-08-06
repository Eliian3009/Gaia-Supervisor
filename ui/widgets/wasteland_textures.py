"""Textures procédurales Wasteland — Mad Max × Doom (rouille, métal, enfer).

Génère des tuiles PNG cacheées pour QSS background-image.
"""
from __future__ import annotations

import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "resources" / "textures" / "wasteland"

_rng = random.Random(0xD00D_FADE)


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _lerp(a: int, b: int, t: float) -> int:
    return int(a + (b - a) * t)


def _mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (_lerp(c1[0], c2[0], t), _lerp(c1[1], c2[1], t), _lerp(c1[2], c2[2], t))


def _noise_layer(size: int, scale: float, base: tuple[int, int, int], var: tuple[int, int, int]) -> list[list[tuple[int, int, int]]]:
    grid = [[base for _ in range(size)] for _ in range(size)]
    for y in range(size):
        for x in range(size):
            n = (_rng.random() + _rng.random() + _rng.random()) / 3.0
            t = 0.35 + 0.3 * n
            grid[y][x] = _mix(base, var, t * scale)
    return grid


def _blit_grid(img, grid) -> None:
    from PIL import Image

    px = img.load()
    for y, row in enumerate(grid):
        for x, rgb in enumerate(row):
            px[x, y] = rgb + (255,)


def _scratches(img, color: tuple[int, int, int], count: int = 40) -> None:
    from PIL import ImageDraw

    draw = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(count):
        x0, y0 = _rng.randint(0, w), _rng.randint(0, h)
        x1 = x0 + _rng.randint(-60, 60)
        y1 = y0 + _rng.randint(-8, 8)
        alpha = _rng.randint(30, 90)
        c = (*color, alpha)
        draw.line((x0, y0, x1, y1), fill=c, width=_rng.randint(1, 2))


def _rust_spots(img, colors: list[tuple[int, int, int]], count: int = 120) -> None:
    from PIL import ImageDraw

    draw = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(count):
        x, y = _rng.randint(0, w - 1), _rng.randint(0, h - 1)
        r = _rng.randint(2, 14)
        c = _rng.choice(colors)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(*c, _rng.randint(40, 140)))


def _hell_cracks(img, glow: tuple[int, int, int], count: int = 18) -> None:
    from PIL import ImageDraw

    draw = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(count):
        x, y = _rng.randint(0, w), _rng.randint(0, h)
        pts = [(x, y)]
        for _ in range(_rng.randint(4, 9)):
            x += _rng.randint(-18, 18)
            y += _rng.randint(-18, 18)
            pts.append((max(0, min(w - 1, x)), max(0, min(h - 1, y))))
        draw.line(pts, fill=(*glow, _rng.randint(80, 200)), width=_rng.randint(1, 3))


def _rivets(img, color: tuple[int, int, int], step: int = 48) -> None:
    from PIL import ImageDraw

    draw = ImageDraw.Draw(img)
    w, h = img.size
    for y in range(step // 2, h, step):
        for x in range(step // 2, w, step):
            draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(*color, 60))
            draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(*_mix(color, (255, 255, 255), 0.2), 40))


def _save(name: str, img) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{name}.png"
    img.save(path, "PNG")
    return str(path.resolve()).replace("\\", "/")


def generate_wasteland_set(
    *,
    bg: str = "#120a06",
    panel: str = "#1c100a",
    panel2: str = "#2a1810",
    accent: str = "#e87830",
    hell: str = "#d94a28",
    line: str = "#5c3820",
    size: int = 256,
) -> dict[str, str]:
    """Génère le pack textures et retourne les chemins absolus."""
    from PIL import Image

    c_bg = _hex_rgb(bg)
    c_panel = _hex_rgb(panel)
    c_panel2 = _hex_rgb(panel2)
    c_accent = _hex_rgb(accent)
    c_hell = _hex_rgb(hell)
    c_line = _hex_rgb(line)

    # ── Fond wasteland (poussière, sable, ciel bas) ──
    img_bg = Image.new("RGBA", (size, size))
    grid = _noise_layer(size, 1.0, c_bg, _mix(c_bg, c_panel, 0.5))
    _blit_grid(img_bg, grid)
    _rust_spots(img_bg, [c_accent, _mix(c_accent, c_hell, 0.4)], 80)
    _scratches(img_bg, _mix(c_line, c_accent, 0.3), 25)
    path_bg = _save("wasteland_bg", img_bg)

    # ── Plaque métal rouillée (Mad Max) ──
    img_metal = Image.new("RGBA", (size, size))
    grid = _noise_layer(size, 1.0, c_panel2, _mix(c_panel2, c_accent, 0.35))
    _blit_grid(img_metal, grid)
    _rust_spots(img_metal, [c_accent, c_hell, _mix(c_accent, (180, 90, 30), 0.5)], 160)
    _scratches(img_metal, _mix(c_line, (220, 200, 180), 0.4), 55)
    _rivets(img_metal, _mix(c_line, c_accent, 0.2))
    path_metal = _save("rusted_metal", img_metal)

    # ── Panneau latéral (plus sombre, rivets) ──
    img_panel = Image.new("RGBA", (size, size))
    grid = _noise_layer(size, 1.0, c_panel, c_panel2)
    _blit_grid(img_panel, grid)
    _rivets(img_panel, c_line, 64)
    _scratches(img_panel, _mix(c_line, c_accent, 0.25), 30)
    path_panel = _save("panel_metal", img_panel)

    # ── Carte UI (grain + rouille légère) ──
    img_card = Image.new("RGBA", (size, size))
    grid = _noise_layer(size, 1.0, _mix(c_panel2, c_bg, 0.15), c_panel2)
    _blit_grid(img_card, grid)
    _rust_spots(img_card, [c_accent, _mix(c_accent, c_hell, 0.3)], 70)
    _scratches(img_card, c_line, 20)
    path_card = _save("card_rust", img_card)

    # ── Enfer Doom (fissures lumineuses) ──
    img_hell = Image.new("RGBA", (size, size))
    grid = _noise_layer(size, 1.0, _mix(c_bg, (20, 4, 2), 0.6), c_panel)
    _blit_grid(img_hell, grid)
    _hell_cracks(img_hell, c_hell, 22)
    _hell_cracks(img_hell, c_accent, 12)
    _rust_spots(img_hell, [c_hell, c_accent], 40)
    path_hell = _save("hell_scorched", img_hell)

    return {
        "bg": path_bg,
        "metal": path_metal,
        "panel": path_panel,
        "card": path_card,
        "hell": path_hell,
    }


_cached: dict[str, str] | None = None


def ensure_textures(theme: dict | None = None) -> dict[str, str]:
    """Retourne les chemins textures (génère si absent ou thème changé)."""
    global _cached
    if theme is None:
        try:
            from ui.themes import get_t

            theme = get_t()
        except Exception:
            theme = {}

    key = (
        theme.get("bg"),
        theme.get("panel"),
        theme.get("panel2"),
        theme.get("accent"),
        theme.get("red"),
    )
    marker = CACHE_DIR / ".palette"
    marker_txt = "|".join(str(x) for x in key)
    if _cached and marker.exists() and marker.read_text(encoding="utf-8") == marker_txt:
        return _cached

    _cached = generate_wasteland_set(
        bg=theme.get("bg", "#120a06"),
        panel=theme.get("panel", "#1c100a"),
        panel2=theme.get("panel2", "#2a1810"),
        accent=theme.get("accent", "#e87830"),
        hell=theme.get("red", "#d94a28"),
        line=theme.get("line", "#5c3820"),
    )
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    marker.write_text(marker_txt, encoding="utf-8")
    return _cached


def qss_bg(path: str, fallback: str, *, opacity_layer: str | None = None) -> str:
    """Fragment QSS background-image avec couleur de repli."""
    if opacity_layer:
        return (
            f"background-color: {opacity_layer}; "
            f"background-image: url({path}); "
            f"background-repeat: repeat; "
        )
    return (
        f"background-color: {fallback}; "
        f"background-image: url({path}); "
        f"background-repeat: repeat; "
    )


def leather_path() -> str | None:
    """Compat ui/themes.py — texture métal rouillé."""
    try:
        return ensure_textures().get("metal")
    except Exception:
        return None
