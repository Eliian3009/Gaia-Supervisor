"""ui/bundle.py — Chargement paresseux des outils UI par onglet (P2 #12).

Évite de charger tous les modules UI au boot : on ne charge que l'onglet
demandé. Chaque "bundle" = un sous-ensemble du ToolRegistry filtré par tag
ou par prefix de nom (ex. "ui_").

Usage :
    from ui.bundle import UIBundle
    bundle = UIBundle()
    tools = bundle.load_tab("vision")   # charge lazy, indexe par tag
"""
from typing import Optional
from pathlib import Path
import sys, os

ROOT = Path(__file__).resolve().parent.parent
for p in (str(ROOT), str(ROOT / "core"), str(ROOT / "modules"), str(ROOT / "kernel")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.pop("GAIA_BASE", None)
import logging
logging.getLogger("gaia.tool").setLevel(logging.CRITICAL)

import kernel.tool as kt


# Mapping onglet UI -> tag(s) utilisés pour filtrer le registre
TAB_TO_TAGS = {
    "vision": ["camera", "frigate", "detection", "ocr", "face"],
    "reseau": ["wifi", "bluetooth", "mesh", "smb", "ssh"],
    "communication": ["oauth", "email", "microsoft_graph", "messaging"],
    "code": ["github", "evaluation"],
    "3d": ["stl", "render", "trimesh"],
    "audio": ["tts", "stt", "voice"],
    "documents": ["pdf", "markdown", "docx", "rag"],
    "archive": ["backup", "security"],
}


class UIBundle:
    """Charge les outils d'un onglet UI à la demande (lazy)."""

    def __init__(self):
        self._reg = None
        self._cache: dict[str, list] = {}

    @property
    def reg(self) -> kt.ToolRegistry:
        if self._reg is None:
            self._reg = kt.get_tool_registry()
        return self._reg

    def load_tab(self, tab: str) -> list:
        """Retourne la liste des outils (Tool) pour un onglet UI.

        Charge lazy + met en cache. Utilise les tags multi-domaines du P1 #7.
        """
        if tab in self._cache:
            return self._cache[tab]
        tags = TAB_TO_TAGS.get(tab, [tab])
        tools = []
        seen = set()
        for tag in tags:
            for t in self.reg.tools_by_tag(tag):
                if t.name not in seen:
                    seen.add(t.name)
                    tools.append(t)
        self._cache[tab] = tools
        return tools

    def available_tabs(self) -> list:
        return sorted(TAB_TO_TAGS.keys())


def load_tab(tab: str):
    """Fonction raccourci (pour l'UI)."""
    return UIBundle().load_tab(tab)
