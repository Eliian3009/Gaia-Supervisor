"""apps/vision/panel.py — Caméras + présence + seuil facial."""
from __future__ import annotations

from PyQt6.QtWidgets import QLabel, QListWidget, QPlainTextEdit, QPushButton, QHBoxLayout

from apps.base import BaseAppPanel


class VisionPanel(BaseAppPanel):
    APP_ID = "vision"
    APP_TITLE = "Vision"
    APP_DESCRIPTION = "Caméras, présence, seuils de reconnaissance"
    APP_ICON = "👁"

    def build_ui(self):
        self.info = QLabel("…")
        self.info.setWordWrap(True)
        self.body_layout.addWidget(self.info)
        self.cams = QListWidget()
        self.body_layout.addWidget(self.cams, 1)
        row = QHBoxLayout()
        btn = QPushButton("Rafraîchir")
        btn.clicked.connect(self.refresh)
        row.addWidget(btn)
        row.addStretch()
        self.body_layout.addLayout(row)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(140)
        self.body_layout.addWidget(self.log)
        self.refresh()

    def refresh(self):
        cams = self.call_tool("list_cameras")
        thr = self.call_tool("recommended_threshold")
        pres = self.call_tool("get_status")
        self.cams.clear()
        payload = cams.get("result", cams) if isinstance(cams, dict) else cams
        if isinstance(payload, list):
            for c in payload:
                self.cams.addItem(str(c))
        elif isinstance(payload, dict):
            for c in payload.get("cameras") or payload.get("result") or []:
                self.cams.addItem(str(c))
            if not self.cams.count():
                self.log.setPlainText(self.fmt_json(cams))
        thr_v = thr.get("result", thr) if isinstance(thr, dict) else thr
        if isinstance(thr_v, dict) and "result" in thr_v:
            thr_v = thr_v["result"]
        self.info.setText(
            f"Seuil recommandé: {thr_v}\n"
            f"Présence: {self.fmt_json(pres.get('result', pres) if isinstance(pres, dict) else pres)[:200]}"
        )
        self.set_status(f"{self.cams.count()} caméra(s)")
