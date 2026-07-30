"""apps/home/panel.py — Domotique (list_devices / toggle)."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QPushButton, QHBoxLayout, QListWidget, QListWidgetItem,
    QLineEdit, QPlainTextEdit, QLabel,
)

from apps.base import BaseAppPanel


class HomePanel(BaseAppPanel):
    APP_ID = "home"
    APP_TITLE = "Domotique"
    APP_DESCRIPTION = "Appareils locaux (Home Assistant si configuré, sinon stub offline)"
    APP_ICON = "🏠"

    def build_ui(self):
        self.body_layout.addWidget(QLabel("Appareils (double-clic = toggle)"))
        self.listw = QListWidget()
        self.listw.itemDoubleClicked.connect(self._toggle_item)
        self.body_layout.addWidget(self.listw, 1)

        row = QHBoxLayout()
        self.entity = QLineEdit()
        self.entity.setPlaceholderText("entity_id (ex: light.salon)")
        row.addWidget(self.entity)
        btn = QPushButton("Toggle")
        btn.setObjectName("primary")
        btn.clicked.connect(self._toggle_manual)
        row.addWidget(btn)
        self.body_layout.addLayout(row)

        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.out.setMaximumHeight(100)
        self.body_layout.addWidget(self.out)
        self.refresh()

    def refresh(self):
        r = self.call_tool("list_devices")
        self.listw.clear()
        if isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error")), error=True)
            self.out.setPlainText(self.fmt_json(r))
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        devices = []
        note = ""
        if isinstance(data, dict):
            devices = data.get("devices") or []
            note = data.get("note", "")
            configured = data.get("configured")
            self.out.setPlainText(self.fmt_json(data, limit=600))
        elif isinstance(data, list):
            devices = data
        for d in devices:
            if isinstance(d, dict):
                eid = d.get("entity_id") or d.get("id") or d.get("name")
                state = d.get("state", "?")
                it = QListWidgetItem(f"{eid}  [{state}]")
                it.setData(Qt.ItemDataRole.UserRole, eid)
                self.listw.addItem(it)
            else:
                self.listw.addItem(str(d))
        if not devices:
            self.listw.addItem("(aucun appareil — contrôleur non configuré)")
        msg = f"{len(devices)} appareil(s)"
        if note:
            msg += f" — {note}"
        self.set_status(msg)

    def _toggle_item(self, item):
        eid = item.data(Qt.ItemDataRole.UserRole)
        if not eid:
            return
        self._do_toggle(str(eid))

    def _toggle_manual(self):
        eid = self.entity.text().strip()
        if not eid:
            self.set_status("entity_id requis", error=True)
            return
        self._do_toggle(eid)

    def _do_toggle(self, entity_id: str):
        r = self.call_tool("toggle", entity_id=entity_id)
        self.out.setPlainText(self.fmt_json(r))
        if isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error")), error=True)
        else:
            inner = r.get("result", r) if isinstance(r, dict) else r
            if isinstance(inner, dict) and inner.get("ok") is False:
                self.set_status(str(inner.get("error")), error=True)
            else:
                stub = isinstance(inner, dict) and inner.get("stub")
                self.set_status("Toggle stub (offline)" if stub else f"Toggle {entity_id}")
        self.refresh()
