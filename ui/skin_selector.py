"""Sélecteur des 5 concepts d'interface unifiée."""
from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel

from core.ui_skin import get_recommended, get_ui_skin, list_concepts, set_ui_skin
from ui.skin_concept_button import SkinConceptButton
from ui.themes import get_t
from ui.pill_metrics import CHROME_SKIN_ROW_H, TAB_SPACING
from ui.ui_typography import chrome_font, chrome_px, organic_family_css


def skin_selector_qss() -> str:
    t = get_t()
    muted = t["muted"]
    fam = organic_family_css()
    return f"""
    QFrame#skin_selector {{
        background: transparent;
        border: none;
    }}
    QLabel#skin_selector_title {{
        font-family: {fam};
        color: {muted};
        font-size: {chrome_px(9)}px;
        font-weight: 700;
        letter-spacing: 0.3px;
        background: transparent;
    }}
    QLabel#skin_selector_hint {{
        font-family: {fam};
        color: {muted};
        font-size: {chrome_px(8)}px;
        background: transparent;
    }}
    """


class SkinSelector(QFrame):
    """Barre des 5 concepts UI — émet skin_changed(slug)."""

    skin_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("skin_selector")
        self.setStyleSheet(skin_selector_qss())
        self.setFixedHeight(CHROME_SKIN_ROW_H)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 3, 10, 3)
        lay.setSpacing(TAB_SPACING)

        title = QLabel("Interface")
        title.setObjectName("skin_selector_title")
        title.setFont(chrome_font(9, weight=QFont.Weight.Bold))
        lay.addWidget(title)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: dict[str, SkinConceptButton] = {}
        self._selected_slug: str | None = None

        for variant in list_concepts():
            btn = SkinConceptButton(variant, self)
            btn.clicked.connect(lambda _checked=False, v=variant: self.select_skin(v.slug))
            self._group.addButton(btn)
            lay.addWidget(btn)
            self._buttons[variant.slug] = btn

        self.select_skin(get_ui_skin() or get_recommended().slug, emit=False)

    def refresh_theme(self) -> None:
        self.setStyleSheet(skin_selector_qss())

    def select_skin(self, slug: str, *, emit: bool = True) -> None:
        if slug == self._selected_slug and emit:
            return
        btn = self._buttons.get(slug)
        if not btn:
            slug = get_recommended().slug
            btn = self._buttons.get(slug)
        if btn:
            btn.setChecked(True)
        self._selected_slug = slug
        set_ui_skin(slug)
        if emit:
            self.skin_changed.emit(slug)

    def get_selected_slug(self) -> str | None:
        return self._selected_slug
