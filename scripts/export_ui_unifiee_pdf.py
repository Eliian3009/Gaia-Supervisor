#!/usr/bin/env python3
"""Export les 5 présentations UI unifiée + index → PDF."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from export_presentation import EXP, html_to_pdf, pdf_to_jpegs, stamp_pdf_footer  # noqa: E402

ALT = ROOT / "docs" / "presentation" / "alternatives-unifiees"
EXPORTS = EXP  # docs/presentation/exports/


def main() -> int:
    if not ALT.is_dir():
        print(f"Manquant: {ALT} — lancez build_ui_unifiee_presentations.py", file=sys.stderr)
        return 1
    EXPORTS.mkdir(parents=True, exist_ok=True)
    jobs = [
        (ALT / "index.html", EXPORTS / "Gaia-Opal-UI-Unifiee-Synthese.pdf", "Gaia-Opal-UI-Unifiee"),
    ]
    for html in sorted(ALT.glob("concept-*.html")):
        num = html.stem.split("-")[1]
        slug = "-".join(html.stem.split("-")[2:])
        pdf = EXPORTS / f"Gaia-Opal-UI-Concept-{num}-{slug}.pdf"
        jobs.append((html, pdf, f"Gaia-Opal-Concept-{num}"))
    ok = 0
    for html, pdf, prefix in jobs:
        if not html.is_file():
            print(f"SKIP: {html.name}", file=sys.stderr)
            continue
        if html_to_pdf(html, pdf):
            stamp_pdf_footer(
                pdf,
                label="Gaia-Opal · Interface unifiée · conception UI",
                skip_first=1,
            )
            n = pdf_to_jpegs(pdf, prefix)
            print(f"PDF OK: {pdf.name} ({n} JPEG)")
            ok += 1
        else:
            print(f"FAIL: {pdf.name}", file=sys.stderr)
    print(f"\n{ok}/{len(jobs)} PDF dans {EXPORTS}")
    return 0 if ok == len(jobs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
