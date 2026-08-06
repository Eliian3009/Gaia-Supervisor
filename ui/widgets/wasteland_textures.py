"""Textures Wasteland — cuivre brossé & acier rouillé (seamless, subtil).

Inspiré des approches PBR / générateurs métal (grain anisotrope, FBM
toroïdal, Voronoi pour rayures et patine) — Mad Max : acier poussiéreux,
orange brûlé ; Doom : contraste fort, fond sombre peu distrayant.
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "resources" / "textures" / "wasteland"
TEXTURE_VERSION = "v4b-subtle-forge"
TILE_SIZE = 512
GEN_SIZE = 256  # génération interne → upscale (plus lisse, plus rapide)


# ── Couleurs & maths ──────────────────────────────────────────────────────────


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


def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _hash2(ix: int, iy: int, seed: int) -> float:
    n = (ix * 374761393 + iy * 668265263 + seed * 982451653) & 0xFFFFFFFF
    n = ((n >> 16) ^ n) * 0x45D9F3B & 0xFFFFFFFF
    n = ((n >> 16) ^ n) * 0x45D9F3B & 0xFFFFFFFF
    return ((n >> 16) ^ n) / 0xFFFFFFFF


# ── Bruit seamless (torus 4D → value noise) ───────────────────────────────────


def _value_noise(x: float, y: float, seed: int) -> float:
    x0, y0 = int(math.floor(x)), int(math.floor(y))
    sx = _smoothstep(x - x0)
    sy = _smoothstep(y - y0)
    n00 = _hash2(x0, y0, seed)
    n10 = _hash2(x0 + 1, y0, seed)
    n01 = _hash2(x0, y0 + 1, seed)
    n11 = _hash2(x0 + 1, y0 + 1, seed)
    nx0 = _lerp(n00, n10, sx)
    nx1 = _lerp(n01, n11, sx)
    return _lerp(nx0, nx1, sy)


def _seamless_noise(x: float, y: float, period: float, seed: int) -> float:
    """Bruit 2D seamless via projection toroïdale (pas de couture visible)."""
    if period <= 0:
        period = 1.0
    u = (x / period) * math.tau
    v = (y / period) * math.tau
    cx, sx = math.cos(u), math.sin(u)
    cy, sy = math.cos(v), math.sin(v)
    s = 3.5
    n1 = _value_noise(cx * s + 1.7, cy * s + 0.3, seed)
    n2 = _value_noise(sx * s - 0.8, sy * s + 2.1, seed + 17)
    n3 = _value_noise((cx + sx) * s * 0.5, (cy + sy) * s * 0.5, seed + 41)
    return (n1 + n2 + n3) / 3.0


def _fbm(
    x: float,
    y: float,
    period: float,
    *,
    octaves: int = 5,
    lacunarity: float = 2.05,
    gain: float = 0.48,
    seed: int = 0,
) -> float:
    amp = 1.0
    freq = 1.0
    total = 0.0
    norm = 0.0
    for i in range(octaves):
        total += amp * _seamless_noise(x * freq, y * freq, period, seed + i * 29)
        norm += amp
        amp *= gain
        freq *= lacunarity
    return total / max(norm, 1e-6)


def _anisotropic_grain(x: float, y: float, period: float, angle_deg: float = 12.0) -> float:
    """Grain brossé très doux — contraste faible, adapté fond UI."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    u = x * ca + y * sa
    v = -x * sa + y * ca
    coarse = _fbm(u * 0.007, v * 0.028, period, octaves=4, gain=0.46, seed=11)
    fine = _fbm(u * 0.018, v * 0.065, period, octaves=3, gain=0.38, seed=67)
    return coarse * 0.58 + fine * 0.42


def _specular_streaks(x: float, y: float, period: float, angle_deg: float = 12.0) -> float:
    """Reflets rasants discrets."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    u = (x * ca + y * sa) / period
    broad = _fbm(x * 0.005, y * 0.005, period, octaves=2, gain=0.5, seed=203)
    wave = math.sin(u * math.tau * 6 + broad * 1.2) * 0.5 + 0.5
    return (wave * 0.35 + broad * 0.65) ** 2.8


def _film_grain(x: float, y: float, period: float) -> float:
    """Grain fin type pellicule — haute fréquence, très faible amplitude."""
    return _fbm(x * 0.09, y * 0.09, period, octaves=2, gain=0.35, seed=907)


def _soft_light_leak(x: int, y: int, size: int) -> float:
    """Lueur ambre douce — coin bas-gauche, style ciné wasteland."""
    nx = x / size
    ny = 1.0 - y / size
    return max(0.0, 1.0 - math.hypot(nx - 0.08, ny - 0.12) * 1.35) ** 2.2


def _voronoi_edge(x: float, y: float, period: float, cells: float = 9.0, seed: int = 5) -> tuple[float, float]:
    """Distance au bord de cellule + identifiant cellule (pour patine localisée)."""
    fx = x / period * cells
    fy = y / period * cells
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    min_dist = 10.0
    second_dist = 10.0
    cell_val = 0.0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx = ix + dx
            cy = iy + dy
            px = cx + _hash2(cx, cy, seed)
            py = cy + _hash2(cx, cy, seed + 1)
            d = math.hypot(px - fx, py - fy)
            if d < min_dist:
                second_dist = min_dist
                min_dist = d
                cell_val = _hash2(cx, cy, seed + 2)
            elif d < second_dist:
                second_dist = d
    edge = second_dist - min_dist
    return edge, cell_val


def _hell_cracks(x: float, y: float, period: float) -> float:
    """Fissures fines + lueur interne (Doom) — pas de taches."""
    edge, _cell = _voronoi_edge(x, y, period, cells=11.0, seed=401)
    crack = max(0.0, 1.0 - edge * 38) ** 5.5
    ember = _fbm(x * 0.009, y * 0.009, period, octaves=2, seed=509) ** 2.5
    return min(1.0, crack * 0.75 + ember * 0.18)


def _ambient_vignette(x: int, y: int, size: int) -> float:
    """Assombrissement doux aux bords — profondeur cinématique."""
    nx = (x / size) * 2 - 1
    ny = (y / size) * 2 - 1
    r = math.sqrt(nx * nx + ny * ny)
    return _smoothstep(min(1.0, r * 0.85))


# ── Composition finale ────────────────────────────────────────────────────────


def _build_surface_rgba(
    size: int,
    *,
    bg: tuple[int, int, int],
    mid: tuple[int, int, int],
    panel2: tuple[int, int, int],
    hi: tuple[int, int, int],
    copper: tuple[int, int, int],
    accent: tuple[int, int, int],
    hell: tuple[int, int, int],
    rust: tuple[int, int, int],
    vein_strength: float = 0.0,
    brush_angle: float = 14.0,
) -> "Image.Image":
    from PIL import Image

    img = Image.new("RGBA", (size, size))
    px = img.load()
    shadow = _lerp3(bg, (0, 0, 0), 0.18)
    period = float(size)

    for y in range(size):
        for x in range(size):
            xf, yf = float(x), float(y)

            grain = _anisotropic_grain(xf, yf, period, brush_angle)
            spec = _specular_streaks(xf, yf, period, brush_angle)
            film = _film_grain(xf, yf, period)
            macro = _fbm(xf * 0.003, yf * 0.003, period, octaves=3, gain=0.5, seed=801)

            # Variation centrée autour de 0 — évite les aplats et les taches
            g = (grain - 0.5) * 2.0
            m = (macro - 0.5) * 2.0
            f = (film - 0.5) * 2.0

            base = _lerp3(shadow, mid, 0.48 + m * 0.12)
            base = _lerp3(base, panel2, g * 0.09)
            base = _lerp3(base, hi, spec * 0.07 + f * 0.025)
            base = _lerp3(base, copper, g * 0.05 + spec * 0.06)

            leak = _soft_light_leak(x, y, size)
            base = _lerp3(base, accent, leak * 0.045)

            if vein_strength > 0:
                crack = _hell_cracks(xf, yf, period)
                base = _lerp3(base, hell, crack * vein_strength * 0.48)
                base = _lerp3(base, accent, crack * vein_strength * 0.22)

            vig = _ambient_vignette(x, y, size)
            base = _lerp3(base, shadow, vig * 0.18)

            px[x, y] = base + (255,)
    return img


def _soften(img, radius: float = 0.35):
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
    c_copper = _lerp3(c_accent, (255, 198, 138), 0.28)
    c_hi = _lerp3(c_panel2, c_copper, 0.18)
    c_rust = _lerp3(c_line, c_hell, 0.45)

    master = _build_surface_rgba(
        GEN_SIZE,
        bg=c_bg,
        mid=c_panel,
        panel2=c_panel2,
        hi=c_hi,
        copper=c_copper,
        accent=c_accent,
        hell=c_hell,
        rust=c_rust,
        vein_strength=0.0,
    )
    master = _soften(master, 0.55)
    if GEN_SIZE != size:
        from PIL import Image

        master = master.resize((size, size), Image.Resampling.LANCZOS)
    path_master = _save("surface_master", master)

    hell_img = _build_surface_rgba(
        GEN_SIZE,
        bg=c_bg,
        mid=c_panel,
        panel2=c_panel2,
        hi=c_hi,
        copper=c_copper,
        accent=c_accent,
        hell=c_hell,
        rust=c_rust,
        vein_strength=0.28,
    )
    hell_img = _soften(hell_img, 0.48)
    if GEN_SIZE != size:
        from PIL import Image

        hell_img = hell_img.resize((size, size), Image.Resampling.LANCZOS)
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
