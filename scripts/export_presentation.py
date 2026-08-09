#!/usr/bin/env python3
"""Export présentation Gaia-Opal → PDF + JPEG (docs/presentation/exports/)."""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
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
    if pdf.is_file():
        pdf.unlink()
    proc = subprocess.Popen([
        *chrome,
        "--no-pdf-header-footer",
        "--disable-extensions",
        "--font-render-hinting=none",
        "--no-first-run",
        "--disable-background-networking",
        f"--print-to-pdf={pdf}",
        html.as_uri(),
    ])
    try:
        for _ in range(180):
            if pdf.is_file() and pdf.stat().st_size > 1024:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=5)
                return True
            if proc.poll() is not None:
                break
            time.sleep(1)
        proc.kill()
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
        proc.wait(timeout=5)
    return pdf.is_file() and pdf.stat().st_size > 1024


def stamp_pdf_footer(pdf: Path, *, label: str, skip_first: int = 1) -> None:
    """Ajoute pied de page professionnel + numérotation."""
    try:
        import fitz
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pymupdf"])
        import fitz

    doc = fitz.open(pdf)
    total = len(doc)
    for i in range(total):
        page = doc[i]
        if i < skip_first:
            continue
        rect = page.rect
        y = rect.height - 28
        page.draw_line((48, y - 4), (rect.width - 48, y - 4), color=(0.16, 0.21, 0.28), width=0.5)
        page.insert_text(
            (48, y + 10),
            label,
            fontsize=7,
            fontname="helv",
            color=(0.53, 0.59, 0.66),
        )
        page_num = f"{i + 1} / {total}"
        tw = fitz.get_text_length(page_num, fontname="helv", fontsize=7)
        page.insert_text(
            (rect.width - 48 - tw, y + 10),
            page_num,
            fontsize=7,
            fontname="helv",
            color=(0.53, 0.59, 0.66),
        )
    doc.save(pdf, incremental=True, encryption=fitz.PDF_ENCRYPT_KEEP)
    doc.close()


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
        (PRES / "modes-novice-expert.html", EXP / "Gaia-Opal-Modes-Novice-Expert.pdf", "Gaia-Opal-Modes"),
        (PRES / "tuto-modes.html", EXP / "Gaia-Opal-Tuto-Modes.pdf", "Gaia-Opal-Tuto"),
        (PRES / "presentation-famille.html", EXP / "Gaia-Opal-Presentation-Famille.pdf", "Gaia-Opal-Famille"),
        (PRES / "presentation-entreprise.html", EXP / "Gaia-Opal-Presentation-Entreprise.pdf", "Gaia-Opal-Entreprise"),
        (PRES / "index.html", EXP / "Gaia-Opal-Presentation-Modules.pdf", "Gaia-Opal-Presentation"),
    ]
    for html, pdf, prefix in jobs:
        if html.is_file() and html_to_pdf(html, pdf):
            if prefix in ("Gaia-Opal-Interfaces", "Gaia-Opal-Modes", "Gaia-Opal-Tuto",
                          "Gaia-Opal-Famille", "Gaia-Opal-Entreprise"):
                label = {
                    "Gaia-Opal-Modes": "Gaia-Opal · Mode simple & expert · v1.2",
                    "Gaia-Opal-Tuto": "Gaia-Opal · Tutoriel complet · v1.2",
                    "Gaia-Opal-Famille": "Gaia-Opal · Guide famille · v1.2",
                    "Gaia-Opal-Entreprise": "Gaia-Opal · Guide entreprise · v1.2",
                }.get(prefix, "Gaia-Opal · Document de présentation · Confidentiel")
                stamp_pdf_footer(pdf, label=label, skip_first=1)
            print(f"PDF OK: {pdf.name}")
            n = pdf_to_jpegs(pdf, prefix)
            print(f"  → {n} JPEG")
    tuto = ROOT / "docs" / "tuto" / "screenshots"
    assets = PRES / "assets"
    for src, out in [
        (tuto / "04-fenetre-mode-expert.png", "Gaia-Opal-Shell-3-colonnes.jpg"),
        (assets / "gaia-opal-cartographie-21-modules.png", "Gaia-Opal-Cartographie-21-modules.jpg"),
    ]:
        if src.is_file():
            png_to_jpg(src, EXP / out)
            print(f"JPG OK: {out}")
    print(f"\nDossier: {EXP}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
