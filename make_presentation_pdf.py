"""make_presentation_pdf.py - Genere le PDF de presentation d'une version d'equipe.

Usage:
  python make_presentation_pdf.py teamA
  python make_presentation_pdf.py teamB

Lit (chemins derives de GAIA_BASE, jamais en dur):
  <GAIA_BASE>/versions/<team>/RAPPORT-TEAM-<X>.md  (rapport d'evaluation)
  <GAIA_BASE>/versions/<team>/ui/themes.py         (themes pour echantillons couleurs)
Produit:
  <GAIA_BASE>/versions/<team>/PRESENTATION-<team>.pdf
"""
import os
import re
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfgen import canvas

VERSIONS = Path(os.environ.get("GAIA_BASE")
                or (Path(os.environ.get("SystemDrive", "C:")) / "Gaia")) / "versions"


def _extract_theme_colors(team_dir: Path):
    """Extrait les couleurs des themes depuis themes.py (best-effort)."""
    themes = {}
    try:
        src = (team_dir / "ui" / "themes.py").read_text(encoding="utf-8")
        # blocs: "Nom Theme": { "bg": "...", "panel": "...", ... }
        for m in re.finditer(r'"([^"]+)":\s*\{\s*"name":\s*"([^"]+)"[^}]*\}', src):
            pass
        # approche simple: chaque cle hex dans un bloc de theme
        cur = None
        for line in src.splitlines():
            nm = re.match(r'\s*"([^"]+)":\s*\{', line)
            if nm:
                cur = nm.group(1)
                themes[cur] = {}
                continue
            if cur:
                kv = re.match(r'\s*"(\w+)":\s*"([#0-9a-fA-F]{7})"', line)
                if kv:
                    themes[cur][kv.group(1)] = kv.group(2)
    except Exception:
        pass
    return themes


def _hex(c):
    return HexColor(c) if re.match(r"^#[0-9a-fA-F]{6}$", c) else HexColor("#888888")


def make_pdf(team: str):
    team_dir = VERSIONS / team
    report = team_dir / f"RAPPORT-TEAM-{team[-1].upper()}.md"
    out = team_dir / f"PRESENTATION-{team}.pdf"

    c = canvas.Canvas(str(out), pagesize=A4)
    w, h = A4
    margin = 18 * mm

    # ===== Page 1 : en-tete =====
    c.setFillColor(HexColor("#1f140c"))
    c.rect(0, h - 34 * mm, w, 34 * mm, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(margin, h - 20 * mm, f"Gaia-Opal — Version {team.upper()}")
    c.setFont("Helvetica", 11)
    c.drawString(margin, h - 28 * mm,
                 "Présentation comparative — interface & thèmes (2026-08-01)")

    # ===== Section 1 : themes + echantillons couleurs =====
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 14)
    y = h - 40 * mm
    c.drawString(margin, y, "1. Thèmes proposés")
    themes = _extract_theme_colors(team_dir)
    y -= 10 * mm
    c.setFont("Helvetica", 10)
    for name, colors in themes.items():
        c.setFillColor(black)
        c.drawString(margin, y, f"• {name}")
        sw = 12 * mm
        gap = 4 * mm
        x = margin + 55 * mm
        for key in ("bg", "panel", "accent", "ink", "muted"):
            col = colors.get(key)
            if col:
                c.setFillColor(_hex(col))
                c.roundRect(x, y - 4 * mm, sw, 8 * mm, 1 * mm, stroke=1, fill=1)
                c.setFillColor(black)
                c.setFont("Helvetica", 6)
                c.drawString(x, y - 7 * mm, key)
                c.setFont("Helvetica", 10)
                x += sw + gap
        y -= 12 * mm
        if y < 40 * mm:
            c.showPage()
            y = h - 15 * mm

    # ===== Section 2 : resume du rapport =====
    c.setFillColor(black)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(margin, y - 4 * mm, "2. Évaluation & corrections")
    y -= 14 * mm
    c.setFont("Helvetica", 9)
    if report.exists():
        txt = report.read_text(encoding="utf-8", errors="replace")
        lines = [l for l in txt.splitlines() if l.strip() and not l.strip().startswith("#")]
        for line in lines[:38]:
            clean = re.sub(r"[|*#`>]", "", line)[:105]
            if not clean.strip():
                continue
            c.drawString(margin + 4 * mm, y, clean)
            y -= 5.5 * mm
            if y < 25 * mm:
                c.showPage()
                c.setFont("Helvetica", 9)
                y = h - 15 * mm
    else:
        c.drawString(margin + 4 * mm, y, "(rapport absent)")

    c.showPage()
    c.save()
    return out


if __name__ == "__main__":
    t = sys.argv[1] if len(sys.argv) > 1 else "teamA"
    p = make_pdf(t)
    print("PDF:", p, p.stat().st_size, "octets")
