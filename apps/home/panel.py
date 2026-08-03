"""Home automation app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QInputDialog, QListWidget, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel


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
        self.device_list.currentItemChanged.connect(self._on_selected)
        self.body_layout.addWidget(self.device_list)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    @staticmethod
    def _device_label(dev: dict) -> str:
        entity = dev.get("entity_id") or dev.get("id") or "?"
        name = dev.get("name") or dev.get("friendly_name") or ""
        state = dev.get("state", "")
        name_s = f"  {name}" if name and name != entity else ""
        state_s = f"  [{state}]" if state not in (None, "") else ""
        return f"{entity}{name_s}{state_s}"

    def refresh(self) -> None:
        res = self.call_tool("list_devices")
        data = res.get("result") if res.get("ok") else {}
        self._devices = (data or {}).get("devices", []) if isinstance(data, dict) else []
        if not self._devices and isinstance(res.get("result"), list):
            self._devices = res.get("result") or []
        self.device_list.clear()
        for dev in self._devices:
            if isinstance(dev, dict):
                self.device_list.addItem(self._device_label(dev))
            else:
                self.device_list.addItem(str(dev))
        self.show_tool_result(res, title="Appareils domotique", output=self.output)

    def _on_selected(self, current, _previous=None) -> None:
        if not current:
            return
        row = self.device_list.currentRow()
        if 0 <= row < len(self._devices) and isinstance(self._devices[row], dict):
            self.emit_preview(self._device_label(self._devices[row]))

    def _selected_entity(self) -> str:
        row = self.device_list.currentRow()
        if 0 <= row < len(self._devices):
            dev = self._devices[row]
            if isinstance(dev, dict):
                return str(dev.get("entity_id") or dev.get("id") or "")
        item = self.device_list.currentItem()
        return item.text().split()[0] if item else ""

    def _toggle(self) -> None:
        entity = self._selected_entity()
        if not entity:
            entity, ok = QInputDialog.getText(self, "Domotique", "entity_id")
            if not ok or not entity:
                return
        res = self.call_tool("toggle", entity_id=entity)
        self.show_tool_result(res, title=f"Toggle {entity}", output=self.output)
        if res.get("ok"):
            self.refresh()
