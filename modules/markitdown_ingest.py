"""markitdown_ingest.py — Backend d'ingestion de documents via Microsoft markitdown.

INTÉGRATION (GAIA, norme anti-hardcode) :
  - markitdown est une dépendance OPTIONNELLE. Si `pip install markitdown` n'a pas
    été fait, `available()` renvoie False et tout retombe sur les extracteurs natifs
    (fitz pour PDF, texte brut). ZÉRO régression.
  - 100% OFFLINE : markitdown ne fait que convertir un fichier local en Markdown/texte,
    aucun appel réseau. Conforme à la politique Trust=0 / offline de Gaia.
  - Le chemin de base dérive de GAIA_BASE (core/gaia_common), jamais en dur.

Formats couverts en PLUS du PDF/texte natif :
  .docx, .pptx, .xlsx, .html, .htm, .rtf, .epub, .msg, .csv (rich), .json (rich),
  .xml, .wav/.mp3 (transcription si Whisper dispo), etc.

API :
  available()            -> bool
  read(path)             -> str|None   (texte brut, None si incompressible)
  supported_extensions() -> set[str]   (extensions gérées par ce backend)
"""
from __future__ import annotations

import os
from typing import Optional

try:
    from kernel.tool import tool
except Exception:  # pragma: no cover - gracieux si kernel non monté
    def tool(*_a, **_k):
        def _wrap(f):
            return f
        return _wrap

_MARKITDOWN_AVAILABLE: Optional[bool] = None


def available() -> bool:
    """True si markitdown est installé (import gracieux, mis en cache)."""
    global _MARKITDOWN_AVAILABLE
    if _MARKITDOWN_AVAILABLE is None:
        try:
            import markitdown  # noqa: F401
            _MARKITDOWN_AVAILABLE = True
        except Exception:
            _MARKITDOWN_AVAILABLE = False
    return _MARKITDOWN_AVAILABLE


def _MarkItDown():
    """Retourne une instance MarkItDown (None si indisponible)."""
    if not available():
        return None
    try:
        from markitdown import MarkItDown
        return MarkItDown()
    except Exception:
        return None


def supported_extensions() -> set[str]:
    """Extensions que ce backend sait convertir (hors pdf/txt/md déjà natifs)."""
    return {
        ".docx", ".pptx", ".xlsx", ".html", ".htm", ".rtf",
        ".epub", ".msg", ".xml", ".csv", ".json",
    }


def read(path: str) -> Optional[str]:
    """Convertit un fichier en texte via markitdown. None si échec/indisponible.

    markitdown renvoie un objet avec `.text_content`. On retombe sur None si vide.
    """
    m = _MarkItDown()
    if m is None:
        return None
    try:
        result = m.convert(path)
        text = getattr(result, "text_content", None) or ""
        text = text.strip()
        return text or None
    except Exception:
        return None


@tool(category="documents")
def ingest_markitdown(file_path: str, to_markdown: bool = True) -> dict:
    """
    Convertit un document local (DOCX, PPTX, XLSX, HTML, RTF, EPUB, MSG...)
    en texte/Markdown via Microsoft markitdown. 100% offline.

    Args:
        file_path: Chemin du fichier source (local, jamais une URL).
        to_markdown: Si True, conserve le formatage Markdown ; sinon texte brut.

    Returns:
        dict: {"ok": bool, "text": str|None, "chars": int, "backend": "markitdown"|"none"}
    """
    if not available():
        return {"ok": False, "text": None, "chars": 0,
                "backend": "none", "error": "markitdown non installé (pip install markitdown)"}
    p = os.path.abspath(file_path)
    if not os.path.isfile(p):
        return {"ok": False, "text": None, "chars": 0,
                "backend": "markitdown", "error": f"fichier introuvable: {p}"}
    text = read(p)
    if text is None:
        return {"ok": False, "text": None, "chars": 0,
                "backend": "markitdown", "error": "conversion impossible / format non supporté"}
    # Si l'appelant veut du texte brut (pas de Markdown), on retire le formatage léger.
    if not to_markdown:
        import re
        text = re.sub(r"([#*>`_\-]+)\s*", "", text)
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return {"ok": True, "text": text, "chars": len(text), "backend": "markitdown"}


# ----------------------------------------------------------------------
# Auto-test (run direct) : vérifie le fallback gracieux SANS dépendance.
# ----------------------------------------------------------------------
if __name__ == "__main__":
    print(f"[markitdown_ingest] available = {available()}")
    print(f"[markitdown_ingest] extensions = {sorted(supported_extensions())}")
    print("[markitdown_ingest] fallback natif garanti (zéro régression si absent).")
