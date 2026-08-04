"""Home automation app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QInputDialog, QListWidget, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class HomePanel(BaseAppPanel):
    APP_ID = "home"
    TITLE = "Maison"
    DESCRIPTION = "Domotique locale: liste appareils et toggle explicite."
    ICON = "🏠"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._devices = []
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        refresh = QPushButton("Lister appareils")
        refresh.clicked.connect(self.refresh)
        row.addWidget(refresh)
        toggle = QPushButton("Toggle")
        toggle.clicked.connect(self._toggle)
        row.addWidget(toggle)
        self.body_layout.addLayout(row)
        self.device_list = QListWidget()
        self.body_layout.addWidget(self.device_list)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        res = self.call_tool("list_devices")
        data = res.get("result") if res.get("ok") else {}
        self._devices = (data or {}).get("devices", []) if isinstance(data, dict) else []
        self.device_list.clear()
        for dev in self._devices:
            if isinstance(dev, dict):
                self.device_list.addItem(f"{dev.get('entity_id', dev.get('id', '?'))}  {dev.get('state', '')}")
            else:
                self.device_list.addItem(str(dev))
        self.output.setPlainText(json_dumps(res))
        self.set_status(f"{self.device_list.count()} appareils.", bool(res.get("ok")))

    def _selected_entity(self) -> str:
        row = self.device_list.currentRow()
        if 0 <= row < len(self._devices):
            dev = self._devices[row]
            if isinstance(dev, dict):
                return dev.get("entity_id") or dev.get("id") or ""
        item = self.device_list.currentItem()
        return item.text().split()[0] if item else ""

    def _toggle(self) -> None:
        entity = self._selected_entity()
        if not entity:
            entity, ok = QInputDialog.getText(self, "Domotique", "entity_id")
            if not ok or not entity:
                return
        res = self.call_tool("toggle", entity_id=entity)
        self.output.setPlainText(json_dumps(res))
        self.set_status("Toggle domotique", bool(res.get("ok")))

