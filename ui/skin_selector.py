"""Sélecteur des 5 concepts d'interface unifiée — boutons animés + icônes SVG."""
from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel

from core.ui_skin import get_recommended, get_ui_skin, list_concepts, set_ui_skin
from ui.skin_concept_button import SkinConceptButton
from ui.themes import get_t


def skin_selector_qss() -> str:
    t = get_t()
    panel = t["panel2"]
    line = t["line"]
    muted = t["muted"]
    return f"""
    QFrame#skin_selector {{
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
            stop:0 {panel}, stop:1 {t["panel"]});
        border-top: 1px solid {line};
        border-bottom: 1px solid {line};
        min-height: 62px;
    }}
    QLabel#skin_selector_title {{
        color: {muted};
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.6px;
    }}
    QLabel#skin_selector_hint {{
        color: {muted};
        font-size: 9px;
        font-weight: 400;
        opacity: 0.85;
    }}
    """


class SkinSelector(QFrame):
    """Barre des 5 concepts UI — émet skin_changed(slug)."""

    skin_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("skin_selector")
        self.setStyleSheet(skin_selector_qss())

        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 6, 14, 6)
        lay.setSpacing(10)

        title_col = QHBoxLayout()
        title_col.setSpacing(2)
        title = QLabel("Interface")
        title.setObjectName("skin_selector_title")
        hint = QLabel("5 modes")
        hint.setObjectName("skin_selector_hint")
        title_col.addWidget(title)
        title_col.addWidget(hint)
        lay.addLayout(title_col)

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

        lay.addStretch()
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
