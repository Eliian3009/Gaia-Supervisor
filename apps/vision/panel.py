"""Vision app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QListWidget, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel


class VisionPanel(BaseAppPanel):
    APP_ID = "vision"
    TITLE = "Vision"
    DESCRIPTION = "Caméras locales, statut présence et seuil facial recommandé."
    ICON = "👁"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        for label, handler in [
            ("Caméras", self._cameras),
            ("Statut", self._status),
            ("Seuil recommandé", self._threshold),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)
        self.camera_list = QListWidget()
        self.body_layout.addWidget(self.camera_list)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)

    def refresh(self) -> None:
        self._cameras()

    def _show(self, title: str, res: dict) -> None:
        self.show_tool_result(res, title=title, output=self.output)

    def _cameras(self) -> None:
        res = self.call_tool("list_cameras")
        self.camera_list.clear()
        cams = res.get("result") if res.get("ok") else []
        if isinstance(cams, dict):
            cams = cams.get("cameras") or cams.get("devices") or []
        for cam in cams or []:
            if isinstance(cam, dict):
                self.camera_list.addItem(f"#{cam.get('index')}  {cam.get('name')}")
            else:
                self.camera_list.addItem(str(cam))
        self._show("Cameras", res)

    def _status(self) -> None:
        self._show("Statut presence", self.call_tool("get_status"))

    def _threshold(self) -> None:
        self._show("Seuil facial", self.call_tool("recommended_threshold"))
