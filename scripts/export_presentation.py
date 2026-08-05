#!/usr/bin/env python3
"""Export présentation Gaia-Opal → PDF + JPEG (docs/presentation/exports/)."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRES = ROOT / "docs" / "presentation"
EXP = PRES / "exports"


def _chrome() -> list[str]:
    for cmd in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(cmd):
            return [cmd, "--headless=new", "--disable-gpu", "--no-sandbox",
                    f"--user-data-dir=/tmp/gaia-chrome-export"]
    return []


def html_to_pdf(html: Path, pdf: Path) -> bool:
    chrome = _chrome()
    if not chrome:
        print("Chrome/Chromium introuvable — PDF non généré", file=sys.stderr)
        return False
    subprocess.run([*chrome, f"--print-to-pdf={pdf}", html.as_uri()], check=False, timeout=180)
    return pdf.is_file()


def pdf_to_jpegs(pdf: Path, prefix: str) -> int:
    try:
        import fitz
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pymupdf"])
        import fitz
    doc = fitz.open(pdf)
    n = 0
    for i in range(len(doc)):
        pix = doc[i].get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
        out = EXP / f"{prefix}-page-{i + 1:02d}.jpg"
        pix.save(str(out))
        n += 1
    doc.close()
    return n


def png_to_jpg(png: Path, jpg: Path) -> None:
    try:
        from PIL import Image
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pillow"])
        from PIL import Image
    Image.open(png).convert("RGB").save(jpg, "JPEG", quality=88, optimize=True)


def main() -> int:
    EXP.mkdir(parents=True, exist_ok=True)
    jobs = [
        (PRES / "interfaces.html", EXP / "Gaia-Opal-Interfaces-21-modules.pdf", "Gaia-Opal-Interfaces"),
        (PRES / "index.html", EXP / "Gaia-Opal-Presentation-Modules.pdf", "Gaia-Opal-Presentation"),
    ]
    for html, pdf, prefix in jobs:
        if html.is_file() and html_to_pdf(html, pdf):
            print(f"PDF OK: {pdf.name}")
            n = pdf_to_jpegs(pdf, prefix)
            print(f"  → {n} JPEG")
    assets = PRES / "assets"
    for name, out in [
        ("gaia-opal-shell-3-colonnes.png", "Gaia-Opal-Shell-3-colonnes.jpg"),
        ("gaia-opal-cartographie-21-modules.png", "Gaia-Opal-Cartographie-21-modules.jpg"),
    ]:
        src = assets / name
        if src.is_file():
            png_to_jpg(src, EXP / out)
            print(f"JPG OK: {out}")
    print(f"\nDossier: {EXP}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
