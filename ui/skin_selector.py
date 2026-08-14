"""Sélecteur des 5 concepts d'interface unifiée."""
from __future__ import annotations

from PyQt6.QtCore import QSize, pyqtSignal
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton

from core.ui_skin import SkinVariant, get_recommended, get_ui_skin, list_concepts, set_ui_skin


class _ConceptButton(QPushButton):
  def __init__(self, variant: SkinVariant, parent=None):
    super().__init__(parent)
    self._variant = variant
    self.setCheckable(True)
    self.setFixedSize(QSize(44, 44))
    self.setToolTip(f"{variant.title}\n{variant.tagline}")
    self.setObjectName(f"skin_btn_{variant.slug}")
    self.setText(variant.icon)
    accent = variant.accent
    self.setStyleSheet(
      f"""
      QPushButton#skin_btn_{variant.slug} {{
        font-size: 16px;
        border: 2px solid {accent};
        border-radius: 22px;
        background-color: transparent;
        color: {accent};
      }}
      QPushButton#skin_btn_{variant.slug}:checked {{
        background-color: {accent};
        color: #1a1614;
      }}
      """
    )

  @property
  def variant(self) -> SkinVariant:
    return self._variant


class SkinSelector(QFrame):
  """Barre des 5 concepts UI — émet skin_changed(slug)."""

  skin_changed = pyqtSignal(str)

  def __init__(self, parent=None):
    super().__init__(parent)
    self.setObjectName("skin_selector")
    lay = QHBoxLayout(self)
    lay.setContentsMargins(12, 2, 12, 2)
    lay.setSpacing(6)
    title = QLabel("Interface")
    title.setObjectName("minimal_muted")
    title.setStyleSheet("font-size: 10px; font-weight: 600;")
    lay.addWidget(title)
    self._group = QButtonGroup(self)
    self._group.setExclusive(True)
    self._buttons: dict[str, _ConceptButton] = {}
    self._selected_slug: str | None = None
    for variant in list_concepts():
      btn = _ConceptButton(variant, self)
      btn.clicked.connect(lambda _checked=False, v=variant: self.select_skin(v.slug))
      self._group.addButton(btn)
      lay.addWidget(btn)
      self._buttons[variant.slug] = btn
    lay.addStretch()
    self.select_skin(get_ui_skin() or get_recommended().slug, emit=False)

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
