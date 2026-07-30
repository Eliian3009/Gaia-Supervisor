"""apps/agenda/panel.py — Agenda quotidien (daily_agent + smart_agenda)."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QPlainTextEdit,
)

from apps.base import BaseAppPanel


class AgendaPanel(BaseAppPanel):
    APP_ID = "agenda"
    APP_TITLE = "Agenda"
    APP_DESCRIPTION = "Planification quotidienne — CRUD local Trust=0"
    APP_ICON = "📋"

    def build_ui(self):
        row = QHBoxLayout()
        self.heure = QLineEdit()
        self.heure.setPlaceholderText("HH:MM")
        self.heure.setMaximumWidth(70)
        self.cat = QLineEdit()
        self.cat.setPlaceholderText("catégorie")
        self.cat.setMaximumWidth(120)
        self.prio = QLineEdit()
        self.prio.setPlaceholderText("prio 1-3")
        self.prio.setMaximumWidth(60)
        row.addWidget(self.heure)
        row.addWidget(self.cat)
        row.addWidget(self.prio)
        self.body_layout.addLayout(row)

        self.texte = QLineEdit()
        self.texte.setPlaceholderText("nouvelle entrée… (Entrée pour ajouter)")
        self.texte.returnPressed.connect(self._add)
        self.body_layout.addWidget(self.texte)

        brow = QHBoxLayout()
        btn = QPushButton("➕ Ajouter")
        btn.setObjectName("primary")
        btn.clicked.connect(self._add)
        brow.addWidget(btn)
        btn_due = QPushButton("⏰ Dûs maintenant")
        btn_due.clicked.connect(self._show_due)
        brow.addWidget(btn_due)
        self.body_layout.addLayout(brow)

        self.body_layout.addWidget(QLabel("Entrées (double-clic = toggle, Suppr = supprimer)"))
        self.listw = QListWidget()
        self.listw.itemDoubleClicked.connect(self._toggle)
        self.body_layout.addWidget(self.listw, 1)

        self.overview = QPlainTextEdit()
        self.overview.setReadOnly(True)
        self.overview.setMaximumHeight(90)
        self.body_layout.addWidget(self.overview)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(8000)
        self.refresh()

    def refresh(self):
        r = self.call_tool("agenda_list")
        self.listw.clear()
        items = []
        if isinstance(r, dict):
            if r.get("ok") is False:
                self.set_status(str(r.get("error", r)), error=True)
                return
            items = r.get("result") if isinstance(r.get("result"), list) else r.get("agenda", [])
            if not isinstance(items, list):
                items = []
        for a in items:
            if not isinstance(a, dict):
                continue
            mark = "✓" if a.get("fait") else "•"
            txt = (
                f"{mark} {a.get('heure') or '--:--'} "
                f"[{a.get('categorie', '')}] (p{a.get('priorite', 2)}) "
                f"{str(a.get('texte', ''))[:60]}"
            )
            it = QListWidgetItem(txt)
            if a.get("fait"):
                it.setForeground(QColor("#5fd38a"))
            it.setData(Qt.ItemDataRole.UserRole, a.get("id"))
            self.listw.addItem(it)

        ov = self.call_tool("overview")
        if isinstance(ov, dict) and ov.get("ok") is not False:
            data = ov.get("result", ov)
            self.overview.setPlainText(self.fmt_json(data, limit=800))
        self.set_status(f"{len(items)} entrée(s)")

    def _add(self):
        t = self.texte.text().strip()
        if not t:
            return
        kwargs = {
            "texte": t,
            "heure": self.heure.text().strip() or None,
            "categorie": self.cat.text().strip() or "perso",
            "priorite": self.prio.text().strip() or 2,
        }
        r = self.call_tool("agenda_add", **kwargs)
        if isinstance(r, dict) and (r.get("ok") is False or r.get("result") is None and "error" in r):
            self.set_status(str(r.get("error", "échec ajout")), error=True)
            return
        if isinstance(r, dict) and r.get("ok") and r.get("result") is None:
            # agenda_add retourne None si invalide
            raw = r.get("result")
            if raw is None and "error" not in r:
                # ToolRegistry wraps None as ok:True result:None
                pass
        self.texte.clear()
        self.heure.clear()
        self.refresh()

    def _toggle(self, item):
        aid = item.data(Qt.ItemDataRole.UserRole)
        if aid is None:
            return
        self.call_tool("agenda_toggle", item_id=aid)
        self.refresh()

    def _show_due(self):
        r = self.call_tool("agenda_due_now")
        data = r.get("result", r) if isinstance(r, dict) else r
        self.overview.setPlainText(self.fmt_json(data, limit=800))
        self.show_result(r if isinstance(r, dict) else {"ok": True}, "Dûs actualisés")

    def keyPressEvent(self, ev):
        if ev.key() == Qt.Key.Key_Delete and self.listw.currentItem():
            aid = self.listw.currentItem().data(Qt.ItemDataRole.UserRole)
            if aid is not None:
                self.call_tool("agenda_del", item_id=aid)
                self.refresh()
        else:
            super().keyPressEvent(ev)
