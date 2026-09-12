"""Textes UI — UTF-8, élision propre, séparation état / détail / compteur."""
from __future__ import annotations

import re
import unicodedata


_SPEC_RE = re.compile(
    r"(\d+\s*ch|\d+\s*Hz|@\s*\d+|x\d+|MB|GB|44100|48000|16000)",
    re.IGNORECASE,
)


def sanitize_ui_text(text: str | None, *, max_len: int = 48) -> str:
    """Nettoie un libellé périphérique : UTF-8, pas de glyphe coupé, pas de NUL."""
    raw = "" if text is None else str(text)
    raw = raw.replace("\x00", "").replace("\r", " ").replace("\n", " ")
    raw = "".join(ch for ch in raw if unicodedata.category(ch)[0] != "C" or ch in "\t ")
    raw = " ".join(raw.split())
    if max_len <= 0 or len(raw) <= max_len:
        return raw
    cut = raw[:max_len].rstrip()
    # Ne pas terminer sur un diacritique isolé / lettre coupée au milieu d'un mot.
    while cut and unicodedata.combining(cut[-1]):
        cut = cut[:-1]
    if cut and cut[-1].isalnum() and max_len < len(raw):
        # élision après le dernier espace si possible
        sp = cut.rfind(" ")
        if sp >= max_len // 2:
            cut = cut[:sp].rstrip()
    return cut.rstrip(" -_.,;:") + "…"


def classify_device_status(raw: str | None) -> tuple[str, str]:
    """Sépare l'état opérationnel (OK / Prêt / Erreur) des specs techniques."""
    text = " ".join(str(raw or "").split())
    if not text:
        return "Inconnu", ""
    if _SPEC_RE.search(text) and not re.fullmatch(r"(OK|OK\.|Prêt|Pret|Erreur|Hors ligne|Inactif)", text, re.I):
        state = "Prêt"
        if re.search(r"(error|fail|ko|hors|offline|inactif)", text, re.I):
            state = "Erreur"
        return state, text
    if re.fullmatch(r"OK\.?", text, re.I):
        return "OK", ""
    if re.fullmatch(r"(Prêt|Pret)", text, re.I):
        return "Prêt", ""
    return text, ""


def format_device_row(kind: str, name: str, status_raw: str, *, max_name: int = 36) -> dict[str, str]:
    etat, detail = classify_device_status(status_raw)
    return {
        "type": sanitize_ui_text(kind, max_len=18) or "—",
        "nom": sanitize_ui_text(name, max_len=max_name) or "—",
        "etat": etat,
        "detail": detail,
    }


def split_status_and_counter(status: str, char_count: int) -> tuple[str, str]:
    """Le message d'état et le compteur de caractères restent deux chaînes distinctes."""
    msg = format_status_line(status)
    return msg, f"{int(char_count)} caractères"


def format_status_line(status: str) -> str:
    from core.live_status import format_probe_error

    text = str(status or "").strip()
    if "caractères" in text and ("Erreur" in text or "HTTPConnection" in text):
        text = text.split("caractères")[0].rstrip(" 0123456789")
    if "HTTPConnectionPool" in text or "Caused by" in text or "/api/tags" in text:
        return format_probe_error(text)
    return text
