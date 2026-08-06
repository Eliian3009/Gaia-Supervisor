#!/usr/bin/env python3
"""Export docs/tuto/tuto-fonctionnement.html → PDF."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from export_presentation import EXP, PRES, html_to_pdf, pdf_to_jpegs, stamp_pdf_footer  # noqa: E402

HTML = ROOT / "docs" / "tuto" / "tuto-fonctionnement.html"
PDF = EXP / "Gaia-Opal-Tuto-Fonctionnement.pdf"


def main() -> int:
    if not HTML.is_file():
        print(f"Manquant: {HTML} — lancez build_tuto_fonctionnement.py", file=sys.stderr)
        return 1
    EXP.mkdir(parents=True, exist_ok=True)
    if html_to_pdf(HTML, PDF):
        stamp_pdf_footer(PDF, label="Gaia-Opal · Tutoriel fonctionnement · v1.2", skip_first=1)
        n = pdf_to_jpegs(PDF, "Gaia-Opal-Tuto-Fonctionnement")
        print(f"PDF OK: {PDF.name} ({n} JPEG)")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
