"""PDF Tools — extraction, merge, split, fill, secure. Auto-registered via @tool decorator."""
import os
import json
from pathlib import Path
from typing import Optional, List, Union
from kernel.tool import tool

# ----------------------------------------------------------------------
# Optional imports (pymupdf, marker-pdf, etc.) - lazy loaded per function
# ----------------------------------------------------------------------


@tool(category="documents")
def pdf_extract_text(
    pdf_path: str,
    pages: Optional[Union[str, List[int]]] = None,
    output_path: Optional[str] = None
) -> dict:
    """
    Extrait le texte d'un PDF (via PyMuPDF/fitz).

    Args:
        pdf_path: Chemin vers le fichier PDF.
        pages: Pages à extraire - "all" (défaut), liste d'index 0-based, ou "1-5".
        output_path: Si fourni, écrit le texte dans ce fichier .txt.

    Returns:
        dict: {"text": str, "pages": int, "chars": int, "output_path": str|None}
    """
    try:
        import fitz  # pymupdf
    except ImportError:
        return {"error": "pymupdf non installé (pip install pymupdf)"}

    path = Path(pdf_path)
    if not path.exists():
        return {"error": f"Fichier introuvable: {pdf_path}"}

    doc = fitz.open(str(path))
    total_pages = len(doc)

    # Parse pages arg
    if pages is None or pages == "all":
        page_indices = list(range(total_pages))
    elif isinstance(pages, str) and "-" in pages:
        start, end = map(int, pages.split("-"))
        page_indices = list(range(start, min(end + 1, total_pages)))
    elif isinstance(pages, list):
        page_indices = [p for p in pages if 0 <= p < total_pages]
    else:
        page_indices = list(range(total_pages))

    text_parts = []
    for i in page_indices:
        page = doc[i]
        text_parts.append(f"--- Page {i+1} ---\n{page.get_text()}")

    full_text = "\n\n".join(text_parts)
    doc.close()

    result = {
        "text": full_text,
        "pages_extracted": len(page_indices),
        "total_pages": total_pages,
        "chars": len(full_text),
        "output_path": None
    }

    if output_path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(full_text, encoding="utf-8")
        result["output_path"] = str(out)

    return result


@tool(category="documents")
def pdf_merge(
    input_paths: List[str],
    output_path: str,
    bookmarks: bool = True
) -> dict:
    """
    Fusionne plusieurs PDF en un seul.

    Args:
        input_paths: Liste des chemins PDF à fusionner (dans l'ordre).
        output_path: Chemin du PDF de sortie.
        bookmarks: Créer des signets pour chaque fichier source.

    Returns:
        dict: {"output_path": str, "pages": int, "files_merged": int}
    """
    try:
        import fitz
    except ImportError:
        return {"error": "pymupdf non installé (pip install pymupdf)"}

    out_doc = fitz.open()
    total_pages = 0

    for idx, in_path in enumerate(input_paths):
        p = Path(in_path)
        if not p.exists():
            out_doc.close()
            return {"error": f"Fichier introuvable: {in_path}"}
        src = fitz.open(str(p))
        page_count = len(src)
        out_doc.insert_pdf(src)
        if bookmarks:
            out_doc.set_toc(out_doc.get_toc() + [[1, p.stem, total_pages + 1]])
        total_pages += page_count
        src.close()

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    out_doc.save(output_path)
    out_doc.close()

    return {
        "output_path": output_path,
        "pages": total_pages,
        "files_merged": len(input_paths)
    }


@tool(category="documents")
def pdf_split(
    pdf_path: str,
    output_dir: str,
    pattern: str = "page_{:03d}.pdf",
    ranges: Optional[List[str]] = None
) -> dict:
    """
    Split un PDF en fichiers séparés.

    Args:
        pdf_path: PDF source.
        output_dir: Dossier de sortie.
        pattern: Modèle nommage (ex: "page_{:03d}.pdf", "chunk_{}.pdf").
        ranges: Optionnel - liste de plages "1-3", "5", "7-9". Si None = 1 page/fichier.

    Returns:
        dict: {"output_dir": str, "files_created": int, "files": List[str]}
    """
    try:
        import fitz
    except ImportError:
        return {"error": "pymupdf non installé (pip install pymupdf)"}

    path = Path(pdf_path)
    if not path.exists():
        return {"error": f"Fichier introuvable: {pdf_path}"}

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(path))
    total = len(doc)
    created = []

    if ranges:
        # Parse ranges like "1-3", "5", "7-9" (1-based pages)
        for r in ranges:
            if "-" in r:
                start, end = map(int, r.split("-"))
            else:
                start = end = int(r)
            start = max(1, start) - 1
            end = min(total, end) - 1
            new_doc = fitz.open()
            new_doc.insert_pdf(doc, from_page=start, to_page=end)
            fname = pattern.format(len(created) + 1)
            out_path = out_dir / fname
            new_doc.save(str(out_path))
            new_doc.close()
            created.append(str(out_path))
    else:
        # 1 page per file
        for i in range(total):
            new_doc = fitz.open()
            new_doc.insert_pdf(doc, from_page=i, to_page=i)
            fname = pattern.format(i + 1)
            out_path = out_dir / fname
            new_doc.save(str(out_path))
            new_doc.close()
            created.append(str(out_path))

    doc.close()

    return {
        "output_dir": str(out_dir),
        "files_created": len(created),
        "files": created
    }


@tool(category="documents")
def pdf_info(pdf_path: str) -> dict:
    """
    Métadonnées et info d'un PDF.

    Args:
        pdf_path: Chemin du PDF.

    Returns:
        dict: {"pages": int, "title": str, "author": str, "subject": str,
               "creator": str, "producer": str, "creation_date": str,
               "mod_date": str, "file_size": int, "encrypted": bool}
    """
    try:
        import fitz
    except ImportError:
        return {"error": "pymupdf non installé (pip install pymupdf)"}

    path = Path(pdf_path)
    if not path.exists():
        return {"error": f"Fichier introuvable: {pdf_path}"}

    doc = fitz.open(str(path))
    meta = doc.metadata
    info = {
        "pages": len(doc),
        "title": meta.get("title", ""),
        "author": meta.get("author", ""),
        "subject": meta.get("subject", ""),
        "creator": meta.get("creator", ""),
        "producer": meta.get("producer", ""),
        "creation_date": meta.get("creationDate", ""),
        "mod_date": meta.get("modDate", ""),
        "file_size": path.stat().st_size,
        "encrypted": doc.needs_pass
    }
    doc.close()
    return info


@tool(category="documents")
def pdf_to_images(
    pdf_path: str,
    output_dir: str,
    dpi: int = 150,
    fmt: str = "png",
    pages: Optional[Union[str, List[int]]] = None
) -> dict:
    """
    Convertit pages PDF en images (PNG/JPG).

    Args:
        pdf_path: PDF source.
        output_dir: Dossier sortie.
        dpi: Résolution (défaut 150).
        fmt: "png" ou "jpg".
        pages: Pages à convertir ("all", liste, ou "1-5").

    Returns:
        dict: {"output_dir": str, "files": List[str], "pages_converted": int}
    """
    try:
        import fitz
    except ImportError:
        return {"error": "pymupdf non installé (pip install pymupdf)"}

    path = Path(pdf_path)
    if not path.exists():
        return {"error": f"Fichier introuvable: {pdf_path}"}

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(path))
    total = len(doc)

    if pages is None or pages == "all":
        page_indices = list(range(total))
    elif isinstance(pages, str) and "-" in pages:
        start, end = map(int, pages.split("-"))
        page_indices = list(range(max(1, start) - 1, min(total, end)))
    elif isinstance(pages, list):
        page_indices = [p for p in pages if 0 <= p < total]
    else:
        page_indices = list(range(total))

    created = []
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)

    for i in page_indices:
        page = doc[i]
        pix = page.get_pixmap(matrix=mat, alpha=(fmt == "png"))
        fname = f"page_{i+1:03d}.{fmt}"
        out_path = out_dir / fname
        pix.save(str(out_path))
        created.append(str(out_path))

    doc.close()

    return {
        "output_dir": str(out_dir),
        "files": created,
        "pages_converted": len(created)
    }


@tool(category="documents")
def pdf_ocr(
    pdf_path: str,
    output_path: Optional[str] = None,
    language: str = "fra+eng",
    dpi: int = 300
) -> dict:
    """
    OCR sur PDF (images scannées) via pymupdf + tesseract (marker-pdf fallback).

    Args:
        pdf_path: PDF source (scanné).
        output_path: Si fourni, écrit le texte OCR dans ce fichier.
        language: Langues tesseract (ex: "fra", "eng", "fra+eng").
        dpi: Résolution pour OCR.

    Returns:
        dict: {"text": str, "pages": int, "output_path": str|None}
    """
    # Try marker-pdf first (better for complex layouts)
    try:
        from marker.convert import convert_single_pdf
        from marker.models import load_all_models

        full_text, _, _ = convert_single_pdf(pdf_path, load_all_models())
        if output_path:
            Path(output_path).write_text(full_text, encoding="utf-8")
        return {"text": full_text, "pages": "unknown", "output_path": output_path}
    except ImportError:
        pass

    # Fallback: pymupdf + tesseract (if available)
    try:
        import fitz
        import pytesseract
        from PIL import Image
    except ImportError:
        return {"error": "marker-pdf ou (pymupdf + pytesseract + pillow) requis"}

    path = Path(pdf_path)
    if not path.exists():
        return {"error": f"Fichier introuvable: {pdf_path}"}

    doc = fitz.open(str(path))
    text_parts = []

    for i in range(len(doc)):
        page = doc[i]
        pix = page.get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img, lang=language)
        text_parts.append(f"--- Page {i+1} ---\n{text}")

    full_text = "\n\n".join(text_parts)
    doc.close()

    if output_path:
        Path(output_path).write_text(full_text, encoding="utf-8")

    return {
        "text": full_text,
        "pages": len(doc),
        "output_path": output_path
    }


@tool(category="documents")
def pdf_secure(
    pdf_path: str,
    output_path: str,
    user_password: str = "",
    owner_password: str = "",
    permissions: int = 0
) -> dict:
    """
    Chiffre/protege un PDF (mots de passe + permissions).

    Args:
        pdf_path: PDF source.
        output_path: PDF protégé en sortie.
        user_password: Mot de passe ouverture (vide = pas de mot de passe).
        owner_password: Mot de passe propriétaire (permissions).
        permissions: Bitmask permissions (pymupdf constants):
            fitz.PDF_PERM_PRINT = 4
            fitz.PDF_PERM_COPY = 16
            fitz.PDF_PERM_ANNOTATE = 32
            fitz.PDF_PERM_FILL_FORM = 256
            0 = toutes permissions (par défaut owner)

    Returns:
        dict: {"output_path": str, "encrypted": bool}
    """
    try:
        import fitz
    except ImportError:
        return {"error": "pymupdf non installé (pip install pymupdf)"}

    path = Path(pdf_path)
    if not path.exists():
        return {"error": f"Fichier introuvable: {pdf_path}"}

    doc = fitz.open(str(path))
    if user_password or owner_password:
        doc.save(
            output_path,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            user_pw=user_password,
            owner_pw=owner_password or user_password,
            permissions=permissions
        )
        encrypted = True
    else:
        doc.save(output_path)
        encrypted = False
    doc.close()

    return {"output_path": output_path, "encrypted": encrypted}


# ----------------------------------------------------------------------
# Self-test (run directly)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print("PDF Tools module loaded. Functions:")
    for name in ["pdf_extract_text", "pdf_merge", "pdf_split",
                 "pdf_info", "pdf_to_images", "pdf_ocr", "pdf_secure"]:
        fn = globals()[name]
        print(f"  @tool def {name}{fn.__annotations__}")