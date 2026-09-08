"""apps/plugins/panel.py — V140 : panneau Plugins (écosystème tiers) pour Gaia-Opal.

Liste les plugins découverts (core/plugin_loader.discover), affiche leur
manifest (version, permissions) et permet de charger / décharger chacun
(load/unload) avec un retour visuel. Trust=0 : le chargement ne se fait
qu'à la demande explicite de l'utilisateur, jamais au boot de ce panneau.
"""
from __future__ import annotations

from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel
from ui.color_constants import C_ACCENT, C_MUTED


class PluginsPanel(BaseAppPanel):
    """Liste et gestion des plugins tiers (V140)."""

    APP_ID = "plugins"
    TITLE = "Plugins"
    DESCRIPTION = "Écosystème open-source : découvrir, charger, décharger."
    ICON = "🧩"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._plugins: list[dict[str, Any]] = []
        self._cards: dict[str, QFrame] = {}
        self._build_ui()
        self.refresh()

    # ---------------------------------------------------------------- UI
    def _build_ui(self) -> None:
        info = QLabel(
            "Un plugin tiers = module Python dans <code>plugins/</code> avec un "
            "<code>manifest.json</code> (version + permissions). "
            "Sandbox : permissions refusées par défaut (fs_read seule par défaut)."
        )
        info.setObjectName("muted")
        info.setWordWrap(True)
        info.setTextFormat(Qt.TextFormat.RichText)
        self.body_layout.addWidget(info)

        self.plugins_host = QWidget()
        self.plugins_layout = QVBoxLayout(self.plugins_host)
        self.plugins_layout.setContentsMargins(0, 0, 0, 0)
        self.plugins_layout.setSpacing(8)
        self.body_layout.addWidget(self.plugins_host)

        self.empty_label = QLabel("Aucun plugin trouvé dans plugins/.")
        self.empty_label.setObjectName("muted")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body_layout.addWidget(self.empty_label)

    # ------------------------------------------------------------- refresh
    def refresh(self) -> None:
        """Redécouvre les plugins et met à jour l'affichage."""
        try:
            import core.plugin_loader as pl

            self._plugins = list(pl.discover())
        except Exception as exc:
            self.set_status(f"plugin_loader indisponible : {exc}", False)
            return
        loaded = set()
        try:
            import core.plugin_loader as pl

            loaded = set(pl.loaded().keys())
        except Exception:
            pass
        self._render(loaded)
        self.set_status(f"{len(self._plugins)} plugin(s) découvert(s).", True)

    # -------------------------------------------------------------- render
    def _render(self, loaded: set[str]) -> None:
        while self.plugins_layout.count():
            item = self.plugins_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        self._cards.clear()
        self.empty_label.setVisible(not self._plugins)
        for plug in self._plugins:
            self.plugins_layout.addWidget(self._make_card(plug, plug["name"] in loaded))

    def _make_card(self, plug: dict[str, Any], is_loaded: bool) -> QFrame:
        card = QFrame()
        card.setObjectName("module_card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(4)

        name = plug.get("name", "?")
        head = QHBoxLayout()
        title = QLabel(name)
        title.setStyleSheet(f"color:{C_ACCENT}; font-size:12px; font-weight:600;")
        head.addWidget(title)

        manifest = plug.get("manifest") or {}
        ver = manifest.get("version", "?")
        badge = QLabel(f"v{ver}")
        badge.setObjectName("tier_badge")
        head.addWidget(badge)

        state = QLabel("● chargé" if is_loaded else "○ non chargé")
        state.setObjectName("trust_dot" if is_loaded else "muted")
        head.addWidget(state)
        head.addStretch()

        btn = QPushButton("Décharger" if is_loaded else "Charger")
        btn.setCheckable(False)
        btn.setFixedHeight(26)
        btn.setToolTip(
            "Charger ce plugin tiers (outils disponibles dans ToolRegistry)"
            if not is_loaded
            else "Desinstaller / deconnecter ce plugin de la session"
        )
        btn.clicked.connect(lambda _=False, n=name: self._toggle(n))
        head.addWidget(btn)
        lay.addLayout(head)

        desc = QLabel(str(manifest.get("description", plug.get("path", ""))))
        desc.setObjectName("muted")
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        lay.addWidget(desc)

        perms = manifest.get("permissions", [])
        if perms:
            p = QLabel("🔐 " + ", ".join(str(x) for x in perms))
            p.setObjectName("muted")
            p.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
            lay.addWidget(p)

        self._cards[name] = card
        return card

    # -------------------------------------------------------------- action
    def _toggle(self, name: str) -> None:
        """Charge ou décharge un plugin, puis re-rend la liste."""
        try:
            import core.plugin_loader as pl

            if name in pl.loaded():
                ok = pl.unload(name)
                self.set_status(f"Plugin « {name} » déchargé." if ok else f"Échec déchargement « {name} ».", ok)
            else:
                r = pl.load(name)
                if r.get("ok"):
                    n = len(r.get("tools", []))
                    self.set_status(f"Plugin « {name} » chargé : {n} outil(s).", True)
                else:
                    self.set_status(f"Plugin « {name} » : {r.get('error', 'échec')}", False)
        except Exception as exc:
            self.set_status(f"Erreur plugins : {exc}", False)
        self.refresh()
