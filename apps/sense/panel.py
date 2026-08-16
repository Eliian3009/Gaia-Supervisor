"""Sense app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QLineEdit

from apps.base import BaseAppPanel


class SensePanel(BaseAppPanel):
    APP_ID = "sense"
    TITLE = "Sense"
    DESCRIPTION = "Présence dans une pièce — capteur Wi-Fi CSI (ESP32)."
    ICON = "📡"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.room = QLineEdit("salon")
        self.room.setPlaceholderText("Nom de la pièce")
        self.body_layout.addWidget(self.room)

        self.add_action_row(
            [("👤 Présence", self._presence), ("🚀 Installer", self._onboard)],
            [("Claim check", self._claim), ("Monitor", self._mon)],
            tooltip_map={
                "👤 Présence": "Afficher la présence détectée",
                "🚀 Installer": "Installer le capteur ESP32",
                "Claim check": "Vérifier la revendication (claim) du capteur",
                "Monitor": "Surveiller le capteur en continu",
            },
        )
        self.install_simple_result_area("Message honnête si le capteur ESP32 est absent.")

    def _onboard(self) -> None:
        from modules.ruview_bridge import onboard

        self.present_result("Installation", onboard("docker-demo"))

    def _presence(self) -> None:
        from modules.ruview_bridge import presence

        self.present_result("Présence", presence(self.room.text().strip() or "salon"))

    def _claim(self) -> None:
        from modules.ruview_bridge import claim_check

        self.present_result("Claim", claim_check(self.room.text().strip() or "test lint"))

    def _mon(self) -> None:
        from modules.ruview_bridge import node_monitor

        self.present_result("Monitor", node_monitor())
