"""Home automation app panel — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QInputDialog, QListWidget

from apps.base import BaseAppPanel, json_dumps


class HomePanel(BaseAppPanel):
    APP_ID = "home"
    TITLE = "Maison"
    DESCRIPTION = "Domotique — allumer et éteindre en un clic explicite."
    ICON = "🏠"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._devices = []
        self._build_ui()

    def _build_ui(self) -> None:
        self.device_list = QListWidget()
        self.body_layout.addWidget(self.device_list, 1)

        self.add_action_row(
            [("🏠 Lister", self.refresh), ("💡 Basculer", self._toggle)],
            [],
            tooltip_map={
                "🏠 Lister": "Lister les appareils connectés (domicotique)",
                "💡 Basculer": "Basculer l'état d'un appareil connecté",
            },
        )
        self.install_simple_result_area("Cliquez « Lister » pour voir vos appareils connectés.")

    def refresh(self) -> None:
        res = self.call_tool("list_devices")
        data = res.get("result") if res.get("ok") else {}
        self._devices = (data or {}).get("devices", []) if isinstance(data, dict) else []
        self.device_list.clear()
        for dev in self._devices:
            if isinstance(dev, dict):
                self.device_list.addItem(f"{dev.get('entity_id', dev.get('id', '?'))}  —  {dev.get('state', '')}")
            else:
                self.device_list.addItem(str(dev))
        self.present_result("Appareils", res)

    def _toggle(self) -> None:
        row = self.device_list.currentRow()
        entity = None
        if 0 <= row < len(self._devices) and isinstance(self._devices[row], dict):
            entity = self._devices[row].get("entity_id") or self._devices[row].get("id")
        if not entity:
            entity, ok = QInputDialog.getText(self, "Domotique", "ID de l'appareil (entity_id) :")
            if not ok or not entity.strip():
                return
            entity = entity.strip()
        res = self.call_tool("toggle", entity_id=entity)
        self.present_result("Basculer", res)
        self.refresh()
