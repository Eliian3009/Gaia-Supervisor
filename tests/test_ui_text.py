"""Textes UI : sanitization UTF-8, état vs détail, erreurs Chat."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("GAIA_TEST_MODE", "1")

import bootstrap  # noqa: F401

from core.ui_text import (
    classify_device_status,
    format_device_row,
    sanitize_ui_text,
    split_status_and_counter,
)


def test_sanitize_keeps_accents_and_elides_cleanly():
    raw = "Périphérique d'interface HID"
    assert sanitize_ui_text(raw, max_len=80) == raw
    short = sanitize_ui_text(raw, max_len=12)
    assert "é" in short or short.startswith("Périph")
    assert "Priphriq" not in short
    assert not short.endswith("é") or len(short) <= 12


def test_sanitize_repairs_mojibake_and_nulls():
    assert "\x00" not in sanitize_ui_text("Cam\x00éra")
    text = sanitize_ui_text("Périphérique")
    assert text == "Périphérique"


def test_classify_device_status_splits_specs():
    state, detail = classify_device_status("2ch @44100Hz")
    assert state in {"Prêt", "OK", "Inconnu"}
    assert "44100" in detail
    ok_state, ok_detail = classify_device_status("OK")
    assert ok_state == "OK"
    assert ok_detail == ""


def test_format_device_row_separates_etat_and_detail():
    row = format_device_row("Micro", "Realtek HD Audio", "2ch @44100Hz")
    assert row["type"] == "Micro"
    assert row["nom"] == "Realtek HD Audio"
    assert row["etat"] != row["detail"]
    assert "44100" in row["detail"]
    assert "2ch" not in row["etat"]


def test_split_status_and_counter_never_fuses():
    status, counter = split_status_and_counter(
        "Erreur: HTTPConnectionPool(host='127.0.0.1', port=11434): Max retries",
        char_count=0,
    )
    assert "caractères" not in status
    assert counter == "0 caractères"
    assert status != counter
