"""Toutes les apps Opal affichent du texte humain (pas de JSON brut par défaut)."""
from __future__ import annotations

import os
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["GAIA_BASE"] = tempfile.mkdtemp(prefix="gaia-all-ui-")
os.environ["GAIA_SIM"] = "1"
os.environ["GAIA_NET_BACKEND"] = "sim"
os.environ["GAIA_BT_BACKEND"] = "sim"

from PyQt6.QtWidgets import QApplication

_QT_APP = None


def _app():
    global _QT_APP
    _QT_APP = QApplication.instance() or _QT_APP or QApplication([])
    return _QT_APP


def _assert_human(text: str, label: str) -> None:
    assert text and text.strip(), f"{label}: vide"
    # JSON object/array dumps start with { or [
    stripped = text.lstrip()
    assert not stripped.startswith("{"), f"{label}: JSON brut detecte — {text[:120]}"
    assert '"ok":' not in text, f"{label}: champ ok JSON — {text[:120]}"


def test_formatters_cover_domains():
    from apps.base import format_user_detail, format_user_result

    health = {
        "ok": True,
        "result": {
            "etat": "degrade",
            "score": 50,
            "offline": True,
            "systems": {"voix": {"ok": True}, "vision_faciale": {"ok": False, "note": "indisponible"}},
        },
    }
    assert "Sante" in format_user_result(health)
    detail = format_user_detail(health)
    _assert_human(detail, "health")
    assert "vision_faciale" in detail

    gh = {
        "ok": True,
        "result": [{"name": "ollama/ollama", "desc": "LLM", "stars": 1, "url": "https://github.com/ollama/ollama"}],
    }
    assert "GitHub" in format_user_result(gh)
    _assert_human(format_user_detail(gh), "github")

    agenda = {"ok": True, "result": {"total": 3, "sans_heure": ["a", "b"], "dus_maintenant": []}}
    assert "Agenda" in format_user_result(agenda)
    _assert_human(format_user_detail(agenda), "agenda")


def test_all_panels_human_output():
    _app()
    from apps.registry import build_panel, list_apps

    app_ids = [a.app_id for a in list_apps() if a.app_id not in ("cube", "chat")]
    assert "network" in app_ids and "mail" in app_ids

    panels = []
    try:
        for app_id in app_ids:
            panel = build_panel(app_id)
            panels.append(panel)
            output = getattr(panel, "output", None)

            if app_id == "files":
                panel._snapshots()
            elif app_id == "health":
                panel._diagnose()
            elif app_id == "home":
                panel.refresh()
            elif app_id == "voice":
                panel._speak()
            elif app_id == "vision":
                panel._threshold()
            elif app_id == "github":
                panel.query.setText("ollama")
                panel._search()
            elif app_id == "studio3d":
                panel.prompt.setText("boite 10mm")
                panel.name.setText("demo")
                panel._generate()
            elif app_id == "dreams":
                panel._last()
            elif app_id == "agenda":
                panel.refresh()
            elif app_id == "terminal":
                panel.tool_name.setText("agenda_list")
                panel.args.setPlainText("{}")
                panel._run()
            elif app_id == "mail":
                panel.to_edit.setText("a@b.c")
                panel.subject_edit.setText("sujet")
                panel.body_edit.setPlainText("corps")
                panel._draft()
            elif app_id == "network":
                panel.refresh()

            status = panel.status_label.text()
            _assert_human(status, f"{app_id}.status")
            if output is not None and output.isVisible() is not False and output.toPlainText().strip():
                # mail output may be hidden until Brut
                if app_id == "mail" and not output.isVisible():
                    continue
                _assert_human(output.toPlainText(), f"{app_id}.output")
    finally:
        for panel in panels:
            panel.deleteLater()


def test_studio3d_accepts_name_kwarg():
    _app()
    from apps.studio3d.panel import Studio3DPanel

    panel = Studio3DPanel()
    try:
        panel.prompt.setText("cube test")
        panel.name.setText("piece_a")
        panel._generate()
        # Must not crash with multiple values for argument 'name'
        assert "name" not in panel.status_label.text().lower() or "erreur" not in panel.status_label.text().lower()
        text = panel.output.toPlainText()
        _assert_human(text, "studio3d")
        assert "multiple values" not in text.lower()
    finally:
        panel.deleteLater()
