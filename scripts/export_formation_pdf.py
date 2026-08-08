#!/usr/bin/env python3
"""Export docs/formation/parcours-developpeur-complet.html → PDF."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from export_presentation import html_to_pdf, stamp_pdf_footer  # noqa: E402

HTML = ROOT / "docs" / "formation" / "parcours-developpeur-complet.html"
EXP = ROOT / "docs" / "formation" / "exports"
PDF = EXP / "Gaia-Formation-Developpeur-Complet.pdf"


def main() -> int:
    if not HTML.is_file():
        print(f"Manquant : {HTML}", file=sys.stderr)
        return 1
    EXP.mkdir(parents=True, exist_ok=True)
    if html_to_pdf(HTML, PDF):
        stamp_pdf_footer(
            PDF,
            label="Gaia-Supervisor · Formation développeur · Parcours complet",
            skip_first=0,
        )
        print(f"PDF OK : {PDF}")
        print(f"       {PDF.relative_to(ROOT)}")
        return 0
    print("Échec de la génération PDF — Chrome/Chromium requis.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
