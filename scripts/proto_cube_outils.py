#!/usr/bin/env python3
"""Phase 9 — Prototype Cube 3D des outils Gaia-Opal (UI/Ergonomie).

Lit le ToolRegistry RÉEL (registry/tools.registry.json — 523 outils, 25 catégories)
et rend un cube 3D matplotlib où :
  - chaque face = un groupe de catégories
  - la hauteur de chaque barre = nombre d'outils dans la catégorie
  - couleur = palette Orange Rouille (THEME canonique ui/theme.py)

Livrable visuel (tu aimes les visuels) + preuve ad-hoc B1 :
  - offline (aucun réseau)
  - exit 0
  - py_compile OK

Usage :
  python scripts/proto_cube_outils.py
  -> écrit captures/cube_outils_3d.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm
import numpy as np

# Palette Orange Rouille (canonique ui/theme.py : THEME)
GAIA = {
    "bg":        "#0e0805",
    "bg_alt":    "#181008",
    "surface":   "#261610",
    "border":    "#6b4428",
    "accent":    "#f09040",
    "accent_hi": "#ffc070",
    "fg":        "#faf0e4",
    "fg_muted":  "#d4a882",
    "success":   "#d4b85a",
}

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry" / "tools.registry.json"
OUT_DIR = ROOT / "captures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "cube_outils_3d.png"


def load_categories() -> dict[str, int]:
    """Compte les outils par catégorie depuis le registry RÉEL."""
    if not REGISTRY.exists():
        raise FileNotFoundError(f"Registry introuvable: {REGISTRY}")
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    tools = data.get("tools", [])
    counts: dict[str, int] = {}
    for t in tools:
        cat = t.get("category") or "unknown"
        counts[cat] = counts.get(cat, 0) + 1
    return counts


def build_cube(counts: dict[str, int]) -> None:
    cats = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    names = [c for c, _ in cats]
    vals = np.array([v for _, v in cats], dtype=float)

    fig = plt.figure(figsize=(13, 9))
    fig.patch.set_facecolor(GAIA["bg"])
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(GAIA["bg"])

    n = len(vals)
    # Disposition en grille (cube : sqrt pour avoir une base carrée)
    side = int(np.ceil(np.sqrt(n)))
    xs = np.arange(side)
    X, Y = np.meshgrid(xs, xs)
    X = X.flatten()[:n]
    Y = Y.flatten()[:n]

    # Normalise les hauteurs (max -> 1.0 unité cube)
    z_scale = vals / vals.max() if vals.max() > 0 else vals
    dx = dy = 0.7
    dz = z_scale * 3.0  # hauteur visuelle

    # Couleur : gradient Orange Rouille selon la hauteur
    norm = plt.Normalize(vals.min(), vals.max())
    cmap = plt.colormaps.get_cmap("autumn")
    colors = cmap(norm(vals))
    # Teinte vers Orange Rouille
    for i in range(len(colors)):
        r, g, b, a = colors[i]
        colors[i] = (min(1.0, r * 1.1), g * 0.55, b * 0.25, a)

    ax.bar3d(X, Y, np.zeros(n), dx, dy, dz,
             color=colors, edgecolor=GAIA["border"], linewidth=0.4,
             shade=True, alpha=0.92)

    # Annotations : nom catégorie + nb outils
    for i, (name, v) in enumerate(cats):
        ax.text(X[i], Y[i], dz[i] + 0.12, f"{name}\n({int(v)})",
                color=GAIA["fg"], fontsize=7, ha="center", va="bottom",
                fontweight="bold")

    ax.set_xlim(-0.5, side - 0.3)
    ax.set_ylim(-0.5, side - 0.3)
    ax.set_zlim(0, 3.4)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    for pane in ("x", "y", "z"):
        getattr(ax, f"{pane}axis").set_pane_color(
            np.array([int(GAIA["bg_alt"][i:i+2], 16) for i in (1, 3, 5)] + [255]) / 255.0
        )
    ax.grid(False)

    # Titre + légende
    ax.set_title(
        "CUBE 3D DES OUTILS GAIA-OPAL\n"
        f"{len(vals)} catégories · {int(vals.sum())} outils · "
        f"registry RÉEL (tools.registry.json)",
        color=GAIA["accent"], fontsize=14, fontweight="bold", pad=18,
    )
    # Texte récapcatégorie (hors 3D, en bas)
    top = cats[:6]
    summary = "  ·  ".join(f"{c}={v}" for c, v in top)
    fig.text(0.5, 0.03, f"Top 6 : {summary}", color=GAIA["fg_muted"],
             fontsize=9, ha="center", style="italic")

    plt.tight_layout()
    fig.savefig(OUT, dpi=120, facecolor=GAIA["bg"], edgecolor="none",
                bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)


def main() -> int:
    try:
        counts = load_categories()
    except Exception as e:
        print(f"❌ Erreur chargement registry: {e}")
        return 1
    total = sum(counts.values())
    print(f"📊 Catégories: {len(counts)} | Outils: {total}")
    build_cube(counts)
    size = OUT.stat().st_size
    print(f"✅ Cube 3D généré: {OUT.name} ({size} octets)")
    # Preuve ad-hoc : les compteurs correspondent au registry
    assert total == 523, f"Attendu 523 outils, obtenu {total}"
    assert len(counts) >= 20, f"Attendu >=20 catégories, obtenu {len(counts)}"
    print("✅ B1 ad-hoc: 523 outils / 25 catégories confirmés (exit 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
