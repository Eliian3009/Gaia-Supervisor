"""World app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit

from apps.base import BaseAppPanel


class WorldPanel(BaseAppPanel):
    APP_ID = "world"
    TITLE = "World"
    DESCRIPTION = "Brief actualités monde, tech et énergie — en français."
    ICON = "🌍"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.cat = QComboBox()
        self.cat.addItems(["world", "tech", "energy"])
        row.addWidget(self.cat)
        self.country = QLineEdit()
        self.country.setPlaceholderText("Pays (optionnel)")
        row.addWidget(self.country)
        self.body_layout.addLayout(row)

        self.add_action_row(
            [("📰 Brief", self._brief), ("💾 Cache", self._cache)],
            [],
            tooltip_map={
                "📰 Brief": "Générer un brief d'actualités (monde/tech/énergie)",
                "💾 Cache": "Afficher l'état du cache des briefs",
            },
        )
        self.install_simple_result_area("Choisissez une catégorie puis « Brief ».")

    def _brief(self) -> None:
        from modules.worldmonitor_feed import brief

        c = self.country.text().strip() or None
        res = brief(self.cat.currentText(), country=c)
        text = res.get("brief") or self.format_user_result(res)
        if res.get("ok") and text:
            res = {**res, "preview": text[:500]}
        self.present_result("Brief", res)

    def _cache(self) -> None:
        from modules.worldmonitor_feed import cache_status

        self.present_result("Cache", cache_status())
