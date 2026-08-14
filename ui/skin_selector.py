"""Sélecteur des 5 concepts d'interface unifiée — boutons animés + icônes SVG."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel

from core.ui_skin import get_recommended, get_ui_skin, list_concepts, set_ui_skin
from ui.amber_glass import paint_amber_glass_panel
from ui.skin_concept_button import SkinConceptButton
from ui.themes import get_t


def skin_selector_qss() -> str:
    t = get_t()
    muted = t["muted"]
    return f"""
    QLabel#skin_selector_title {{
        color: {muted};
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.6px;
        background: transparent;
    }}
    QLabel#skin_selector_hint {{
        color: {muted};
        font-size: 9px;
        font-weight: 400;
        opacity: 0.85;
        background: transparent;
    }}
    """


class SkinSelector(QFrame):
    """Barre des 5 concepts UI — émet skin_changed(slug)."""

    skin_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("skin_selector")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setStyleSheet(skin_selector_qss())
        self.setMinimumHeight(64)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 8, 14, 8)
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

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        paint_amber_glass_panel(painter, rect, radius=0, relief=0.85)
        painter.end()
        super().paintEvent(event)

    def refresh_theme(self) -> None:
        self.setStyleSheet(skin_selector_qss())
        self.update()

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
