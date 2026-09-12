"""ui/nav_two_tier.py — Navigation principale à 2 niveaux (refonte Ga-ia).

LIGNE 1 (onglets principaux) : Accueil, Médias, Quotidien, Fichiers, Réseau, Outils
LIGNE 2 (sous-onglets) : change selon l'onglet actif (voir _SUBTABS).

Chaque sous-onglet émet sub_tab_selected(app_id, detail=None) ou, pour le
toggle 'Auto', auto_toggled(bool). Les app_id pointent vers les panneaux
REELS de apps/registry.py (panel_index).

Créé par le framework Superviseur Ga-ia (refonte UI). Ne touche pas au boot.
"""
from __future__ import annotations

from PyQt6.QtCore import QSize, Qt, pyqtSignal
from PyQt6.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ui.amber_glass_pill import AmberGlassPillButton
from ui.pill_metrics import (
    CHROME_ROW_MARGINS,
    TAB_RELIEF,
    TAB_ROW_HEIGHT,
    TAB_SPACING,
)
from ui.ui_typography import chrome_font

# --- Définition des onglets (LIGNE 1) ---
_MAIN_TABS = ["Accueil", "Médias", "Quotidien", "Fichiers", "Réseau", "Outils"]

# --- Sous-onglets (LIGNE 2) : app_id réel + detail optionnel ---
# detail est transmis au panneau cible (set_sub_tab) si la méthode existe.
_SUBTABS = {
    "Accueil": [
        ("Accueil", "cube", None),
        ("Ga-ia", "gaia_hub", None),
        ("Chat", "chat", None),
        ("Autopilot", "autopilot", None),
        ("Auto", "__auto__", None),  # toggle, pas un panneau
    ],
    "Médias": [
        ("Images", "imagegen", None),
        ("Création", "creation_hub", None),
        ("3D", "studio3d", None),
        ("Rêves", "dreams", None),
        ("Voix", "voice", None),
    ],
    "Quotidien": [
        ("Agenda", "agenda", None),
        ("Courriel", "mail", None),
        ("Contacts", "contacts", None),
        ("Notes", "notes", None),
    ],
    "Fichiers": [
        ("Fichiers", "files", None),
        ("Savoir", "knowledge", None),
        ("RAG", "rag", None),
    ],
    "Réseau": [
        ("Connexion", "connection_hub", None),
        ("Réseau", "network", None),
        ("Vision", "vision", None),
        ("Maison", "home", None),
    ],
    "Outils": [
        ("Paramètres", "settings", None),
        ("Plugins", "plugins", None),
        ("Terminal", "terminal", None),
        ("Déploiement", "deploy", None),
        ("Santé", "health", None),
        ("Système", "system", None),
        ("GitHub", "github", None),
        ("Code", "codegraph", None),
        ("Skills", "skills", None),
        ("Flotte", "fleet", None),
        ("Sense", "sense", None),
        ("Monde", "world", None),
        ("Unreal", "unreal", None),
        ("Pentest", "pentest_hub", None),
    ],
}

_ICONS = {
    "Accueil": "🏠",
    "Médias": "🎨",
    "Quotidien": "📅",
    "Fichiers": "📁",
    "Réseau": "🌐",
    "Outils": "⚙",
}


class NavTwoTier(QFrame):
    """Barre de navigation principale à 2 niveaux."""

    main_tab_changed = pyqtSignal(str)
    sub_tab_selected = pyqtSignal(str, object)  # app_id, detail|None
    auto_toggled = pyqtSignal(bool)

    def __init__(self, parent=None, initial_main: str = "Accueil"):
        super().__init__(parent)
        self.setObjectName("nav_two_tier")
        self._main = initial_main
        self._main_btns: dict[str, AmberGlassPillButton] = {}
        self._sub_btns: list[AmberGlassPillButton] = []
        self._auto_btn = None
        self._main_group = QButtonGroup(self)
        self._main_group.setExclusive(True)
        self._sub_group = QButtonGroup(self)
        self._sub_group.setExclusive(True)
        self._active_app: str | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(*CHROME_ROW_MARGINS)
        root.setSpacing(4)

        # LIGNE 1
        self._row1 = QHBoxLayout()
        self._row1.setContentsMargins(*CHROME_ROW_MARGINS)
        self._row1.setSpacing(TAB_SPACING)
        for name in _MAIN_TABS:
            b = AmberGlassPillButton(f"{_ICONS.get(name, '•')} {name}")
            b.setCheckable(True)
            b.clicked.connect(lambda _checked=False, n=name: self.set_main_tab(n))
            self._main_group.addButton(b)
            self._main_btns[name] = b
            self._row1.addWidget(b)
        self._row1.addStretch(1)
        root.addLayout(self._row1, 0)

        # LIGNE 2
        self._row2 = QHBoxLayout()
        self._row2.setContentsMargins(*CHROME_ROW_MARGINS)
        self._row2.setSpacing(TAB_SPACING)
        root.addLayout(self._row2, 1)

        self.set_main_tab(initial_main)

    def set_main_tab(self, name: str) -> None:
        if name not in _MAIN_TABS:
            return
        self._main = name
        for n, b in self._main_btns.items():
            b.setChecked(n == name)
        self._build_sub_row(name)
        self.main_tab_changed.emit(name)

    def _build_sub_row(self, name: str) -> None:
        for w in self._sub_btns:
            w.deleteLater()
        self._sub_btns.clear()
        while self._row2.count():
            item = self._row2.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()
        self._auto_btn = None
        for btn in list(self._sub_group.buttons()):
            self._sub_group.removeButton(btn)

        for label, app_id, detail in _SUBTABS[name]:
            if app_id == "__auto__":
                b = AmberGlassPillButton(f"🔁 {label}")
                b.setCheckable(True)
                b.clicked.connect(lambda _checked=False: self.auto_toggled.emit(
                    not self._auto_state()))
                self._auto_btn = b
                self._row2.addWidget(b)
                continue
            b = AmberGlassPillButton(label)
            b.setCheckable(True)
            b.setProperty("app_id", app_id)
            b.clicked.connect(
                lambda _checked=False, a=app_id, d=detail: self._on_sub_clicked(a, d))
            self._sub_group.addButton(b)
            self._sub_btns.append(b)
            self._row2.addWidget(b)
        self._row2.addStretch(1)
        self._sync_sub_checked()

    def _on_sub_clicked(self, app_id: str, detail) -> None:
        self._active_app = app_id
        self._sync_sub_checked()
        self.sub_tab_selected.emit(app_id, detail)

    def _sync_sub_checked(self) -> None:
        for b in self._sub_btns:
            b.setChecked(b.property("app_id") == self._active_app)

    def set_active_app(self, app_id: str) -> None:
        """Coche un seul sous-onglet (et son onglet principal) pour app_id."""
        if not app_id:
            return
        target_main = None
        for main, subs in _SUBTABS.items():
            for _label, aid, _detail in subs:
                if aid == app_id:
                    target_main = main
                    break
            if target_main:
                break
        self._active_app = app_id
        if target_main and target_main != self._main:
            self.set_main_tab(target_main)
        else:
            self._sync_sub_checked()
        for n, b in self._main_btns.items():
            b.setChecked(n == self._main)

    def _auto_state(self) -> bool:
        return bool(self._auto_btn and self._auto_btn.isChecked())

    def set_auto(self, on: bool) -> None:
        if self._auto_btn:
            self._auto_btn.setChecked(on)
