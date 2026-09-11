"""Navigation expert : rail vertical gauche, pas NavTwoTier en 2 rangées haut.

Produit Julien : l’UI actuelle (NavTwoTier Accueil/Médias/… en haut) est
l’ancienne disposition d’onglets. Cible = ExpertSidebar (284 px) à gauche.
V94 = studio création, pas un layout.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_expert_shell_imports_and_widths_left_sidebar():
    src = (ROOT / "ui" / "expert_shell.py").read_text(encoding="utf-8")
    assert "from ui.expert_sidebar import ExpertSidebar" in src
    assert "WIDTH = 0" not in src
    assert "ExpertSidebar.WIDTH" in src or "WIDTH = 284" in src
    assert "chrome_lay.addWidget(self.nav_two_tier)" not in src


def test_expert_shell_mounts_sidebar_in_body_before_stage():
    src = (ROOT / "ui" / "expert_shell.py").read_text(encoding="utf-8")
    body_at = src.find("self._body")
    assert body_at != -1
    chunk = src[body_at:]
    assert "expert_sidebar" in chunk
    insert = chunk.find("insertWidget(0") 
    add = chunk.find("addWidget(self.expert_sidebar")
    assert insert != -1 or add != -1


def test_skin_layout_hides_horizontal_nav_keeps_sidebar():
    src = (ROOT / "ui" / "skin_layouts.py").read_text(encoding="utf-8")
    assert "nav_two_tier" in src
    assert "expert_sidebar" in src
    assert "setVisible(False)" in src


def test_getting_started_documents_left_rail():
    gs = (ROOT / "docs" / "GETTING-STARTED.md").read_text(encoding="utf-8")
    assert "expert_sidebar.py" in gs
    assert "284" in gs
    ep = (ROOT / "docs" / "ENTRYPOINTS.md").read_text(encoding="utf-8")
    low = ep.lower()
    assert "rail" in low or "sidebar" in low
    assert "navtwotier" in low.replace(" ", "") or "deux rangées" in low or "gauche" in low
