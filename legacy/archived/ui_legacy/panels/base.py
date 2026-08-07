"""ui/panels/base.py — Classe de base commune à tous les panneaux Gaia-Opal.

Réduit la répétition : expose get_t(), apply_theme_opal(), et des helpers
de style (label/button) pour un code de panneau concis et cohérent.
`refresh_theme()` : hook appelé par main_window après un changement de thème ;
les panels qui figent des couleurs en QSS locale le surchargent pour
re-styler leurs widgets depuis le thème courant.
"""
from PyQt6.QtWidgets import QFrame, QLabel, QPushButton
from PyQt6.QtCore import Qt

from ui.themes import get_t, apply_theme_opal, THEMES, THEME_NAMES, _current_theme_name


class PanelBase(QFrame):
    """Base pour tous les panneaux. Donne accès au thème courant + helpers."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName(self.__class__.__name__.lower().replace("panel", ""))

    # --- thème ---
    def t(self):
        """Raccourci : dict de thème courant."""
        return get_t()

    def apply_theme(self, widget=None):
        """Ré-applique le thème sur un widget (utile après changement de thème)."""
        apply_theme_opal(widget or self)

    def refresh_theme(self):
        """Re-style les widgets locaux après changement de thème (surchargé
        par les panels qui figent des couleurs en QSS locale)."""
        pass

    # --- helpers de style ---
    def label(self, text, *, obj=None, size=12, bold=False, color_key="ink"):
        """Crée un QLabel stylé selon le thème courant."""
        t = self.t()
        style = f"font-size:{size}px;"
        if bold:
            style += "font-weight:600;"
        style += f"color:{t.get(color_key, t['ink'])};"
        if obj:
            style += f"background:transparent;"
        lbl = QLabel(text)
        lbl.setStyleSheet(style)
        if obj:
            lbl.setObjectName(obj)
        return lbl

    def button(self, text, *, primary=False, obj=None):
        """Crée un QPushButton stylé (primary = accent plein)."""
        btn = QPushButton(text)
        if primary:
            btn.setObjectName("primary")
        if obj:
            btn.setObjectName(obj)
        return btn

    def title(self, text):
        """Label titre de panneau (accent, 14px, gras)."""
        return self.label(text, obj="title", size=14, bold=True, color_key="accent")
