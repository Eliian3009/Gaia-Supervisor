"""Textures Wasteland premium — métal cuivré continu, sans bruit."""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "resources" / "textures" / "wasteland"
TEXTURE_VERSION = "v3-premium-copper"
TILE_SIZE = 640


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
    fx = (x / size) * math.tau
    fy = (y / size) * math.tau
    v = 0.0
    v += math.sin(fx + 0.4) * math.cos(fy * 0.9 + 0.2) * 0.38
    v += math.sin(2 * fx + 1.1) * math.cos(2 * fy + 0.7) * 0.24
    v += math.cos(3 * fx - 0.3) * math.sin(3 * fy + 1.2) * 0.16
    return (v + 0.78) / 1.56


def _brush_field(x: int, y: int, size: int) -> float:
    fy = (y / size) * math.tau
    fx = (x / size) * math.tau
    fine = (math.sin(fy * 36 + math.sin(fx * 1.6) * 0.12) + 1) * 0.5
    broad = (math.sin(fy * 8 + math.cos(fx * 2.2) * 0.25) + 1) * 0.5
    return fine * 0.55 + broad * 0.45


def _specular_field(x: int, y: int, size: int) -> float:
    """Reflets cuivre — bandes lumineuses douces."""
    fy = (y / size) * math.tau
    fx = (x / size) * math.tau
    band = max(0.0, math.cos(fy * 14 + math.sin(fx * 3) * 0.4))
    return band**3.2


def _patina_field(x: int, y: int, size: int) -> float:
    return _seamless_field(x, y, size) ** 1.35


def _vein_field(x: int, y: int, size: int) -> float:
    fx = (x / size) * math.tau
    fy = (y / size) * math.tau
    a = abs(math.sin(fx * 1.8 + math.sin(fy * 2.4) * 0.65))
    b = abs(math.cos(fy * 1.4 + math.cos(fx * 1.9) * 0.5))
    v = min(a, b)
    return max(0.0, 1.0 - v * 5.5) ** 2.8


def _plate_ao(x: int, y: int, step: int) -> float:
    """Ombre douce aux joints de tôle."""
    gx = x % step
    gy = y % step
    edge = min(gx, step - gx, gy, step - gy)
    if edge >= 8:
        return 0.0
    return (1.0 - edge / 8.0) * 0.28


def _plate_highlight(x: int, y: int, step: int) -> float:
    gx = x % step
    gy = y % step
    if gx <= 1 or gy <= 1:
        return 0.22
    return 0.0


def _rivet(x: int, y: int, step: int) -> float:
    if x % step != step // 2 or y % step != step // 2:
        return 0.0
    return 0.35


def _build_master_rgba(
    size: int,
    *,
    bg: tuple[int, int, int],
    mid: tuple[int, int, int],
    panel2: tuple[int, int, int],
    hi: tuple[int, int, int],
    copper: tuple[int, int, int],
    accent: tuple[int, int, int],
    hell: tuple[int, int, int],
    line: tuple[int, int, int],
    vein_strength: float = 0.0,
    plate_step: int = 160,
) -> "Image.Image":
    from PIL import Image

    img = Image.new("RGBA", (size, size))
    px = img.load()
    shadow = _lerp3(bg, (0, 0, 0), 0.25)
    for y in range(size):
        for x in range(size):
            brush = _brush_field(x, y, size)
            patina = _patina_field(x, y, size)
            spec = _specular_field(x, y, size)

            base = _lerp3(shadow, mid, 0.35 + brush * 0.45)
            base = _lerp3(base, panel2, brush * 0.35 + patina * 0.2)
            base = _lerp3(base, hi, spec * 0.42 + brush * 0.12)
            base = _lerp3(base, copper, patina * 0.28 + spec * 0.08)
            base = _lerp3(base, accent, patina * 0.12)

            if vein_strength > 0:
                vein = _vein_field(x, y, size)
                base = _lerp3(base, hell, vein * vein_strength * 0.55)
                base = _lerp3(base, accent, vein * vein_strength * 0.35)

            ao = _plate_ao(x, y, plate_step)
            base = _lerp3(base, shadow, ao)
            hl = _plate_highlight(x, y, plate_step)
            base = _lerp3(base, hi, hl)
            base = _lerp3(base, copper, _rivet(x, y, plate_step))

            px[x, y] = base + (255,)
    return img


def _soften(img, radius: float = 0.6):
    from PIL import ImageFilter

    if radius <= 0:
        return img
    return img.filter(ImageFilter.GaussianBlur(radius=radius))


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
    c_bg = _hex_rgb(bg)
    c_panel = _hex_rgb(panel)
    c_panel2 = _hex_rgb(panel2)
    c_accent = _hex_rgb(accent)
    c_hell = _hex_rgb(hell)
    c_line = _hex_rgb(line)
    c_copper = _lerp3(c_accent, (255, 200, 140), 0.35)
    c_hi = _lerp3(c_panel2, c_copper, 0.22)

    master = _build_master_rgba(
        size,
        bg=c_bg,
        mid=c_panel,
        panel2=c_panel2,
        hi=c_hi,
        copper=c_copper,
        accent=c_accent,
        hell=c_hell,
        line=c_line,
        vein_strength=0.0,
    )
    master = _soften(master, 0.45)
    path_master = _save("surface_master", master)

    hell_img = _build_master_rgba(
        size,
        bg=c_bg,
        mid=c_panel,
        panel2=c_panel2,
        hi=c_hi,
        copper=c_copper,
        accent=c_accent,
        hell=c_hell,
        line=c_line,
        vein_strength=0.32,
    )
    hell_img = _soften(hell_img, 0.55)
    path_hell = _save("surface_hell", hell_img)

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


def glass_tint(hex_color: str, alpha: float = 0.65) -> str:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def qss_surface(path: str, tint: str, *, fixed: bool = True) -> str:
    attach = "background-attachment: fixed;" if fixed else ""
    return (
        f"background-color: {tint}; "
        f"background-image: url({path}); "
        f"background-repeat: repeat; "
        f"{attach}"
    )


def qss_bg(path: str, fallback: str, *, opacity_layer: str | None = None) -> str:
    return qss_surface(path, opacity_layer or fallback)


def leather_path() -> str | None:
    try:
        return ensure_textures().get("master")
    except Exception:
        return None
