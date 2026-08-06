"""Textures Wasteland — surfaces continues, sans bruit (Mad Max × Doom).

Une tuile maîtresse seamless 512px, alignée sur toute la fenêtre via
background-attachment: fixed pour la continuité visuelle.
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "resources" / "textures" / "wasteland"
TEXTURE_VERSION = "v2-smooth-seamless"
TILE_SIZE = 512


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp3(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(_lerp(c1[0], c2[0], t)),
        int(_lerp(c1[1], c2[1], t)),
        int(_lerp(c1[2], c2[2], t)),
    )


def _seamless_field(x: int, y: int, size: int) -> float:
    """Champ périodique 0..1 — aucune couture aux bords de la tuile."""
    fx = (x / size) * math.tau
    fy = (y / size) * math.tau
    v = 0.0
    v += math.sin(fx) * math.cos(fy) * 0.40
    v += math.sin(2 * fx + 0.9) * math.cos(2 * fy + 1.4) * 0.22
    v += math.cos(3 * fx - 0.4) * math.sin(3 * fy + 0.6) * 0.14
    v += math.sin(4 * fx + 1.8) * math.sin(4 * fy - 1.1) * 0.08
    return (v + 0.84) / 1.68


def _brush_field(x: int, y: int, size: int) -> float:
    """Stries métal brossé — continues horizontales + légère vague."""
    fy = (y / size) * math.tau
    fx = (x / size) * math.tau
    stripe = (math.sin(fy * 28 + math.sin(fx * 2) * 0.15) + 1) * 0.5
    wave = (math.sin(fx * 3 + math.cos(fy * 2) * 0.3) + 1) * 0.5
    return stripe * 0.72 + wave * 0.28


def _patina_field(x: int, y: int, size: int) -> float:
    """Oxydation douce — grandes zones, pas de grain."""
    return _seamless_field(x, y, size) ** 1.6


def _vein_field(x: int, y: int, size: int) -> float:
    """Veines lumineuses Doom — lignes larges et lisses."""
    fx = (x / size) * math.tau
    fy = (y / size) * math.tau
    a = abs(math.sin(fx * 2.2 + math.sin(fy * 3.1) * 0.8))
    b = abs(math.cos(fy * 1.7 + math.cos(fx * 2.4) * 0.6))
    v = min(a, b)
    return max(0.0, 1.0 - v * 6.0) ** 2.2


def _plate_lines(x: int, y: int, size: int, step: int) -> float:
    """Joints de tôle discrets — grille alignée, seamless."""
    gx = x % step
    gy = y % step
    edge = min(gx, step - gx, gy, step - gy)
    if edge <= 1:
        return 1.0
    if edge <= 3:
        return (3 - edge) / 3.0 * 0.35
    return 0.0


def _build_master_rgba(
    size: int,
    *,
    bg: tuple[int, int, int],
    mid: tuple[int, int, int],
    hi: tuple[int, int, int],
    accent: tuple[int, int, int],
    hell: tuple[int, int, int],
    line: tuple[int, int, int],
    vein_strength: float = 0.0,
    plate_step: int = 128,
) -> "Image.Image":
    from PIL import Image

    img = Image.new("RGBA", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            brush = _brush_field(x, y, size)
            patina = _patina_field(x, y, size)
            base = _lerp3(bg, mid, brush * 0.55 + patina * 0.25)
            base = _lerp3(base, hi, brush * 0.18)
            base = _lerp3(base, accent, patina * 0.22)
            if vein_strength > 0:
                vein = _vein_field(x, y, size)
                base = _lerp3(base, hell, vein * vein_strength)
                base = _lerp3(base, accent, vein * vein_strength * 0.45)
            joint = _plate_lines(x, y, size, plate_step)
            if joint > 0:
                base = _lerp3(base, line, joint * 0.55)
            px[x, y] = base + (255,)
    return img


def _save(name: str, img) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{name}.png"
    img.save(path, "PNG", optimize=True)
    return str(path.resolve()).replace("\\", "/")


def generate_wasteland_set(
    *,
    bg: str = "#120a06",
    panel: str = "#1c100a",
    panel2: str = "#2a1810",
    accent: str = "#e87830",
    hell: str = "#d94a28",
    line: str = "#5c3820",
    size: int = TILE_SIZE,
) -> dict[str, str]:
    """Génère le pack — une surface maîtresse + variante veines pour mode simple."""
    c_bg = _hex_rgb(bg)
    c_panel = _hex_rgb(panel)
    c_panel2 = _hex_rgb(panel2)
    c_accent = _hex_rgb(accent)
    c_hell = _hex_rgb(hell)
    c_line = _hex_rgb(line)
    c_hi = _lerp3(c_panel2, c_accent, 0.12)

    master = _build_master_rgba(
        size,
        bg=c_bg,
        mid=c_panel,
        hi=c_hi,
        accent=c_accent,
        hell=c_hell,
        line=c_line,
        vein_strength=0.0,
        plate_step=128,
    )
    path_master = _save("surface_master", master)

    hell_img = _build_master_rgba(
        size,
        bg=c_bg,
        mid=c_panel,
        hi=c_hi,
        accent=c_accent,
        hell=c_hell,
        line=c_line,
        vein_strength=0.38,
        plate_step=128,
    )
    path_hell = _save("surface_hell", hell_img)

    # Alias — même tuile partout pour continuité (teinte via background-color QSS)
    return {
        "master": path_master,
        "bg": path_master,
        "metal": path_master,
        "panel": path_master,
        "card": path_master,
        "hell": path_hell,
    }


_cached: dict[str, str] | None = None


def ensure_textures(theme: dict | None = None) -> dict[str, str]:
    """Retourne les chemins textures (régénère si palette ou version change)."""
    global _cached
    if theme is None:
        try:
            from ui.themes import get_t

            theme = get_t()
        except Exception:
            theme = {}

    marker = CACHE_DIR / ".palette"
    marker_txt = TEXTURE_VERSION + "|" + "|".join(
        str(theme.get(k, "")) for k in ("bg", "panel", "panel2", "accent", "red", "line")
    )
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


def qss_surface(path: str, tint: str, *, fixed: bool = True) -> str:
    """Fragment QSS — texture continue alignée sur la fenêtre."""
    attach = "background-attachment: fixed;" if fixed else ""
    return (
        f"background-color: {tint}; "
        f"background-image: url({path}); "
        f"background-repeat: repeat; "
        f"{attach}"
    )


def qss_bg(path: str, fallback: str, *, opacity_layer: str | None = None) -> str:
    """Compat — utilise la surface continue."""
    return qss_surface(path, opacity_layer or fallback)


def leather_path() -> str | None:
    try:
        return ensure_textures().get("master")
    except Exception:
        return None
