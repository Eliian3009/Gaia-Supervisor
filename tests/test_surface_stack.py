"""Tests pile de surfaces Wasteland homogène."""
from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_APP = QApplication.instance() or QApplication([])


def test_canvas_has_texture_url_only_once(monkeypatch):
    from ui import card_styles
    from ui.themes import THEMES, set_theme
    from ui.widgets import wasteland_textures

    monkeypatch.setattr(
        wasteland_textures,
        "ensure_textures",
        lambda _theme: {"master": "/tmp/copper-console-canvas.png"},
    )

    set_theme("Copper Console")
    card_styles.sync_from_theme(THEMES["Copper Console"])
    canvas = card_styles.canvas_background_qss(THEMES["Copper Console"])
    assert canvas.count("background-image") == 1
    assert "background-attachment: fixed" in canvas
    assert "background-image" not in card_styles.CARD_QSS


def test_cards_use_glass_without_texture():
    from ui import card_styles
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    card_styles.sync_from_theme(THEMES["Copper Console"])
    assert "background-image" not in card_styles.CARD_QSS
    assert "rgba(" in card_styles.CARD_QSS


def test_shell_glass_no_duplicate_texture():
    from ui.card_styles import shell_qss, sync_from_theme
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    t = THEMES["Copper Console"]
    sync_from_theme(t)
    qss = shell_qss(t["panel"], t["line"])
    assert qss.count("background-image") == 0
    assert "expert_sidebar" in qss


def _rule_body(qss: str, selector: str) -> str:
    """Retourne le corps d'une règle QSS ciblée pour vérifier le contrat visuel."""
    for rule in qss.split("}"):
        if "{" not in rule:
            continue
        selectors, body = rule.split("{", 1)
        if selector.strip() == selectors.strip():
            return body
        selectors_list = [s.strip() for s in selectors.split(",")]
        if selector in selectors_list:
            return body
    raise AssertionError(f"Règle QSS absente : {selector}")


def test_section_card_has_raised_fourteen_px_two_edge_shell():
    """Catches a module shell flattened to one border or a smaller radius."""
    from ui import card_styles
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    card_styles.sync_from_theme(THEMES["Copper Console"])
    section = _rule_body(card_styles.CARD_QSS, "QFrame#module_shell")

    assert "border-radius: 14px;" in section
    assert "border-top: 1px solid rgba(" in section
    assert "border-bottom: 1px solid rgba(" in section


def test_result_inset_has_recessed_two_edge_surface():
    """Catches result fields that lose their shallow highlight and lower recession."""
    from ui import card_styles
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    card_styles.sync_from_theme(THEMES["Copper Console"])
    inset = _rule_body(card_styles.CARD_QSS, "QTextEdit#preview_box, QLabel#friendly_result")

    assert "background: rgba(" in inset
    assert "border-top: 1px solid rgba(" in inset
    assert "border-bottom: 1px solid rgba(" in inset


def test_minimal_shell_uses_smoked_two_edge_surface_without_texture():
    """Catches minimal chrome becoming transparent or owning canvas texture."""
    from ui.minimal_qss import minimal_shell_qss
    from ui.themes import THEMES

    shell = _rule_body(minimal_shell_qss(THEMES["Copper Console"]), "QFrame#minimal_header")
    assert "background: rgba(" in shell
    assert "border-top: 1px solid rgba(" in shell
    assert "border-bottom: 1px solid rgba(" in shell
    assert "background-image" not in shell


def test_minimal_shell_effective_rules_keep_two_edges_on_every_chrome_section():
    """Catches later minimal-QSS rules that flatten the rail or chip-bar shell."""
    from ui.minimal_qss import minimal_shell_qss
    from ui.themes import THEMES

    qss = minimal_shell_qss(THEMES["Copper Console"])
    for selector in (
        "QFrame#minimal_header",
        "QFrame#minimal_agent_rail",
        "QFrame#module_chip_bar",
    ):
        shell = _rule_body(qss, selector)
        assert "background: rgba(" in shell
        assert "border-top: 1px solid rgba(" in shell
        assert "border-bottom: 1px solid rgba(" in shell


def test_copper_texture_direction_drives_generation_and_cache_marker(monkeypatch, tmp_path):
    """Catches Copper texture direction silently falling back to the legacy angle."""
    from ui.themes import THEMES
    from ui.widgets import wasteland_textures

    generated: list[dict] = []
    monkeypatch.setattr(wasteland_textures, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(wasteland_textures, "_cached", None)
    monkeypatch.setattr(
        wasteland_textures,
        "generate_wasteland_set",
        lambda **kwargs: generated.append(kwargs) or {"master": "/tmp/copper.png"},
    )

    copper = THEMES["Copper Console"]
    wasteland_textures.ensure_textures(copper)

    assert copper["texture_direction"] != 14.0
    assert generated[0]["brush_angle"] == copper["texture_direction"]
    assert str(copper["texture_direction"]) in (tmp_path / ".palette").read_text(encoding="utf-8")


def test_active_theme_switch_rebuilds_minimal_shell_from_copper_tokens():
    """Catches Copper shell QSS reusing a previously active palette after switching."""
    from ui.minimal_qss import _rgba, minimal_shell_qss
    from ui.themes import THEMES, set_theme

    set_theme("Gaia Crystal")
    crystal_qss = minimal_shell_qss()
    set_theme("Copper Console")
    copper_qss = minimal_shell_qss()

    copper = THEMES["Copper Console"]
    copper_header = _rule_body(copper_qss, "QFrame#minimal_header")
    assert _rgba(copper["panel"], 0.72) in copper_header
    assert _rgba(copper["accent"], 0.20) in copper_header
    assert _rgba(copper["panel"], 0.72) not in crystal_qss


def test_task_4_shared_named_selectors_and_token_invariants():
    """Vérifie la présence et le respect des tokens pour les sélecteurs de Task 4."""
    from ui import card_styles
    from ui.themes import THEMES, set_theme

    set_theme("Copper Console")
    copper = THEMES["Copper Console"]
    card_styles.sync_from_theme(copper)
    qss = card_styles.CARD_QSS

    # 1. Action secondaire dans les modules
    btn_sec = _rule_body(qss, "QPushButton#secondary")
    assert "border-radius: 6px;" in btn_sec
    assert card_styles.C_PANEL2 in btn_sec or "background:" in btn_sec

    # 2. Badge agent center-stage
    agent_badge = _rule_body(qss, "QLabel#center_agent_badge")
    assert "border-radius: 8px;" in agent_badge

    # 3. Live feed card & list
    live_card = _rule_body(qss, "QFrame#live_card")
    assert "border-radius: 8px;" in live_card
    assert "border:" in live_card

    # 4. Carte d'aperçu 3D
    preview_box = _rule_body(qss, "QLabel#studio3d_preview")
    assert "border-radius: 8px;" in preview_box


def test_trust_dot_style_and_token_dynamics(monkeypatch):
    """Vérifie que la présentation Trust=0/Trust=1 utilise les tokens sémantiques."""
    from apps.network.panel import NetworkPanel
    from ui.themes import set_theme

    monkeypatch.setenv("GAIA_SIMPLE_UI", "0")
    set_theme("Copper Console")
    panel = NetworkPanel()
    panel._refresh_trust_btn()

    # Dans l'état Trust=0 (par défaut sans autopilot autonome actif)
    # trust_dot doit avoir un border-radius de 7px et dériver de la couleur warning/red (pas de hex en dur #e67e22)
    dot_qss = panel.trust_dot.styleSheet()
    assert "border-radius:7px" in dot_qss or "border-radius: 7px" in dot_qss
    assert "#e67e22" not in dot_qss  # Pas de hardcode #e67e22


