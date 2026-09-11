"""split_thinking_and_answer — séparation réflexion / réponse (console v9.3)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_think_tags():
    from gaia_opal import split_thinking_and_answer

    think, ans = split_thinking_and_answer("<think>je calcule 6*7</think>\n42")
    assert think == "je calcule 6*7"
    assert ans == "42"


def test_thinking_tags():
    from gaia_opal import split_thinking_and_answer

    think, ans = split_thinking_and_answer(
        "<thinking>étape 1</thinking>\nVoici la suite."
    )
    assert think == "étape 1"
    assert ans == "Voici la suite."


def test_markdown_thinking_fence():
    from gaia_opal import split_thinking_and_answer

    raw = "```thinking\nplan A\n```\nRéponse finale"
    think, ans = split_thinking_and_answer(raw)
    assert think == "plan A"
    assert ans == "Réponse finale"


def test_reflexion_reponse_labels():
    from gaia_opal import split_thinking_and_answer

    think, ans = split_thinking_and_answer(
        "Réflexion: je vérifie le contexte\nRéponse: c’est bon"
    )
    assert "vérifie le contexte" in think
    assert ans == "c’est bon"


def test_ollama_thinking_field_via_wrap():
    from gaia_opal import split_thinking_and_answer, wrap_ollama_thinking

    wrapped = wrap_ollama_thinking(
        {"response": "42", "thinking": "6 fois 7"}
    )
    assert "<think>" in wrapped
    think, ans = split_thinking_and_answer(wrapped)
    assert think == "6 fois 7"
    assert ans == "42"


def test_ollama_reasoning_field():
    from gaia_opal import wrap_ollama_thinking, split_thinking_and_answer

    wrapped = wrap_ollama_thinking(
        {"response": "ok", "reasoning": "pourquoi"}
    )
    think, ans = split_thinking_and_answer(wrapped)
    assert think == "pourquoi"
    assert ans == "ok"


def test_plain_answer_has_empty_thinking():
    from gaia_opal import split_thinking_and_answer

    think, ans = split_thinking_and_answer("Juste une réponse.")
    assert think == ""
    assert ans == "Juste une réponse."


def test_wrap_skips_if_tags_already_present():
    from gaia_opal import wrap_ollama_thinking

    raw = wrap_ollama_thinking(
        {
            "response": "<think>déjà</think>\nfin",
            "thinking": "doublon",
        }
    )
    assert raw.count("<think>") == 1
    assert "déjà" in raw
    assert "doublon" not in raw


def test_strip_thinking_placeholder():
    from gaia_opal import strip_thinking_placeholder

    cleaned = strip_thinking_placeholder(
        "Vous: salut\n[qwen3:4b réfléchit...]\n"
    )
    assert "réfléchit" not in cleaned
    assert "Vous: salut" in cleaned


def test_update_reply_shows_thinking_then_answer():
    """ChatPage : placeholder retiré, blocs Réflexion puis Réponse."""
    import os

    import pytest

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    if os.environ.get("GAIA_SKIP_GUI_TESTS") == "1":
        pytest.skip("GAIA_SKIP_GUI_TESTS=1")
    try:
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        pytest.skip("PyQt6 requis")

    from gaia_opal import ChatPage

    app = QApplication.instance() or QApplication([])
    page = ChatPage(None)
    page.chat_area.setPlainText("Vous: 6*7\n[qwen3:4b réfléchit...]\n")
    page._update_reply("<think>produit</think>\n42")
    shown = page.chat_area.toPlainText()
    page.deleteLater()
    app.processEvents()
    assert "réfléchit" not in shown
    assert "💭 Réflexion" in shown
    assert "produit" in shown
    assert "🤖 Réponse" in shown
    assert "42" in shown
    assert shown.index("💭 Réflexion") < shown.index("🤖 Réponse")
