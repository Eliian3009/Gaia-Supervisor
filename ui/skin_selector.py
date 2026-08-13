"""
ui/skin_selector.py — Sélecteur de skin interface unifiée (5 concepts).

Intègre les 5 concepts UI (scripts/skin_interface_unifiee.py) comme
variantes thématiques dans le shell expert Gaia-Opal.

Usage dans GaiaExpertShell:

    self.skin_selector = SkinSelector()
    self.skin_selector.skin_changed.connect(self.apply_skin)

Trust=0 : aucune donnée personnelle ne transite par le sélecteur.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from skin_interface_unifiee import list_concepts, SkinVariant  # noqa: E402


class _ConceptButton(QPushButton):
    """Bouton circulaire représentant un concept UI."""

    # Mappage slug → emoji/icone + couleur accent
    _ICONS = {
        "chat-first": "💬",
        "hub-tuiles": "◼",
        "rail-contextuel": "│",
        "onglets-recherche": "⋯",
        "flux-unique": "↓",
    }
    _ACCENTS = {
        "chat-first": "#25d36e",
        "hub-tuiles": "#0078d7",
        "rail-contextuel": "#f09040",
        "onglets-recherche": "#674ea7",
        "flux-unique": "#008080",
    }

    def __init__(self, variant: SkinVariant, parent=None):
        super().__init__(parent)
        self._variant = variant
        self.setCheckable(True)
        self.setFixedSize(QSize(48, 48))
        self.setToolTip(f"{variant.title}\n{variant.tagline}")
        self.setObjectName(f"skin_btn_{variant.slug}")
        self._update_style()

    @property
    def variant(self) -> SkinVariant:
        return self._variant

    def _update_style(self) -> None:
        v = self._variant
        icon = self._ICONS.get(v.slug, "○")
        accent = self._ACCENTS.get(v.slug, "#f09040")
        self.setText(icon)
        self.setStyleSheet(f"""
            #skin_btn_{v.slug} {{
                font-size: 18px;
                border: 2px solid {accent};
                border-radius: 24px;
                background-color: transparent;
            }}
            #skin_btn_{v.slug}:checked {{
                background-color: {accent};
                color: #1a1a2e;
            }}
        """)


class SkinSelector(QFrame):
    """Barre horizontale des 5 concepts UI unifiée.

    Émet skin_changed(slug) quand l'utilisateur clique sur un concept.
    """
    skin_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("skin_selector")
        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(8, 4, 8, 4)
        self._layout.setSpacing(6)
        self._layout.addStretch(1)
        self._button_group: QButtonGroup = QButtonGroup(self)
        self._button_group.setExclusive(True)
        self._selected_slug: str | None = None
        self._buttons: dict[str, _ConceptButton] = {}
        self._build_buttons()
        self._layout.addStretch(1)
        # Skin par défaut = conseil du module
        rec = list_concepts() and __import__(
            "skin_interface_unifiee", fromlist=["get_recommended"]
        ).get_recommended()
        if rec:
            self.select_skin(rec.slug)

    def _build_buttons(self) -> None:
        concepts = list_concepts()
        if not concepts:
            _placeholder = QLabel("Aucun concept UI disponible", self)
            _placeholder.setStyleSheet("color: #888;")
            self._layout.addWidget(_placeholder)
            return
        for variant in concepts:
            btn = _ConceptButton(variant, self)
            btn.clicked.connect(lambda _checked=False, v=variant: self.select_skin(v.slug))
            self._button_group.addButton(btn)
            self._layout.addWidget(btn)
            self._buttons[variant.slug] = btn
        # Label titre
        title = QLabel("Concepts UI", self)
        title.setStyleSheet("color: #888; font-size: 11px; font-weight: 600;")
        self._layout.insertWidget(0, title)

    def select_skin(self, slug: str) -> None:
        """Sélectionne un skin par slug (sans émettre si identique)."""
        if slug == self._selected_slug:
            return
        btn = self._buttons.get(slug)
        if btn:
            btn.setChecked(True)
            self._selected_slug = slug
            # Mise à jour visuelle des autres boutons
            for other_slug, other_btn in self._buttons.items():
                if other_slug != slug:
                    other_btn.setChecked(False)
            self.skin_changed.emit(slug)

    def get_selected_slug(self) -> str | None:
        return self._selected_slug

    def apply_skin(self, slug: str, panel: QFrame) -> None:
        """Applique les styles CSS du concept au panel donné.

        Hook à brancher depuis GaiaExpertShell.apply_skin().
        """
        variant = None
        for v in list_concepts():
            if v.slug == slug:
                variant = v
                break
        if not variant:
            return
        accent = variant.accent
        panel.setStyleSheet(f"""
            QFrame#expert_stage_host {{
                border-left: 3px solid {accent};
            }}
            QPushButton {{
                border-radius: 6px;
            }}
        """)
        QToolTip.setTextFormat(panel, Qt.TextFormat.PlainText)
