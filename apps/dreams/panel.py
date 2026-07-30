"""apps/dreams/panel.py — Rêves Gaia (dream_cycle / last / all + illustrate)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QPushButton, QHBoxLayout, QPlainTextEdit, QListWidget, QLabel,
)

from apps.base import BaseAppPanel


class DreamsPanel(BaseAppPanel):
    APP_ID = "dreams"
    APP_TITLE = "Rêves"
    APP_DESCRIPTION = "Génération onirique depuis souvenirs — détournement productif"
    APP_ICON = "💭"

    def build_ui(self):
        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.body_layout.addWidget(self.out, 1)

        row = QHBoxLayout()
        btn = QPushButton("✨ Rêver")
        btn.setObjectName("primary")
        btn.clicked.connect(self._dream)
        row.addWidget(btn)
        btn_last = QPushButton("Dernier")
        btn_last.clicked.connect(self._last)
        row.addWidget(btn_last)
        btn_all = QPushButton("Historique")
        btn_all.clicked.connect(self._all)
        row.addWidget(btn_all)
        btn_ill = QPushButton("🎨 Illustrer")
        btn_ill.clicked.connect(self._illustrate)
        row.addWidget(btn_ill)
        self.body_layout.addLayout(row)

        self.body_layout.addWidget(QLabel("Historique"))
        self.listw = QListWidget()
        self.listw.setMaximumHeight(140)
        self.listw.itemClicked.connect(self._show_item)
        self.body_layout.addWidget(self.listw)

        self._last_text = ""
        self.refresh()

    def refresh(self):
        self._all()

    def _dream(self):
        self.set_status("Cycle de rêve…")
        r = self.call_tool("dream_cycle")
        if isinstance(r, dict) and r.get("ok") is False:
            self.out.setPlainText(str(r.get("error", r)))
            self.set_status(str(r.get("error")), error=True)
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        text = data.get("text", str(data)) if isinstance(data, dict) else str(data)
        self._last_text = text
        self.out.setPlainText(text if isinstance(data, str) else self.fmt_json(data))
        self.set_status("Rêve généré")
        self._all()

    def _last(self):
        r = self.call_tool("dream_last")
        if isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error")), error=True)
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        if not data:
            self.out.setPlainText("(aucun rêve)")
            self.set_status("Pas de rêve")
            return
        if isinstance(data, dict):
            self._last_text = data.get("text", "")
            self.out.setPlainText(self.fmt_json(data))
        else:
            self.out.setPlainText(str(data))
        self.set_status("Dernier rêve")

    def _all(self):
        r = self.call_tool("dream_all", limit=10)
        self.listw.clear()
        if isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error")), error=True)
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        items = data if isinstance(data, list) else []
        for d in items:
            if isinstance(d, dict):
                preview = (d.get("text") or "")[:80]
                self.listw.addItem(f"{d.get('ts', '?')} — {preview}")
            else:
                self.listw.addItem(str(d)[:80])
        self.set_status(f"{len(items)} rêve(s)")

    def _show_item(self, item):
        self.out.setPlainText(item.text())

    def _illustrate(self):
        text = self._last_text or self.out.toPlainText().strip()
        if not text:
            self.set_status("Aucun texte à illustrer", error=True)
            return
        self.set_status("Illustration…")
        r = self.call_tool("illustrate", text=text[:500])
        if isinstance(r, dict) and r.get("ok") is False:
            self.set_status(str(r.get("error", "illustration échouée")), error=True)
            self.out.appendPlainText(f"\n⚠ illustrate: {r.get('error')}")
            return
        data = r.get("result", r) if isinstance(r, dict) else r
        self.out.appendPlainText("\n── Illustration ──\n" + self.fmt_json(data, limit=600))
        self.set_status("Illustration OK" if isinstance(data, dict) and data.get("ok", True) else "Terminé")
