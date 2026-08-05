"""Vision app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QListWidget, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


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
            ("Scène HF", self._scene_hf),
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
        # Differe pour ne pas bloquer l'affichage du panel (list_cameras fait
        # 8 tentatives DSHOW qui peuvent etre lentes / lever une exception C++).
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(0, self._cameras)

    def _show(self, title: str, res: dict) -> None:
        self.output.setPlainText(json_dumps(res))
        self.set_status(title, bool(res.get("ok")))

    def _cameras(self) -> None:
        res = self.call_tool("list_cameras")
        self.camera_list.clear()
        cams = res.get("result") if res.get("ok") else []
        for cam in cams or []:
            if isinstance(cam, dict):
                self.camera_list.addItem(f"#{cam.get('index')}  {cam.get('name')}")
            else:
                self.camera_list.addItem(str(cam))
        self._show("Caméras", res)

    def _status(self) -> None:
        self._show("Statut présence", self.call_tool("get_status"))

    def _threshold(self) -> None:
        self._show("Seuil facial", self.call_tool("recommended_threshold"))

    def _scene_hf(self) -> None:
        self._show("Scène HF (opt-in)", self.call_tool("hf_scene_describe", image_path="", question="Décris la scène"))

