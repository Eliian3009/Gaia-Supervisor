"""Skills hub — vue simple."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QListWidget, QPlainTextEdit

from apps.base import BaseAppPanel, json_dumps


class SkillsPanel(BaseAppPanel):
    APP_ID = "skills"
    TITLE = "Skills"
    DESCRIPTION = "Compétences locales — le chat les utilise automatiquement."
    ICON = "🧩"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._adhd = False
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText("Rechercher une compétence…")
        self.query.returnPressed.connect(self._search)
        row.addWidget(self.query, 1)
        self.body_layout.addLayout(row)

        self.add_action_row(
            [("📋 Tout lister", self.refresh), ("🔍 Chercher", self._search)],
            [("Mode ADHD", self._toggle_adhd)],
        )

        self.list = QListWidget()
        self.list.currentItemChanged.connect(self._on_select)
        self.body_layout.addWidget(self.list, 1)

        self.body = QPlainTextEdit()
        self.body.setReadOnly(True)
        self.body.setMaximumHeight(120)
        self.body_layout.addWidget(self.body)

    def refresh(self) -> None:
        res = self.call_tool("skills_list")
        self.list.clear()
        if res.get("ok"):
            items = res.get("result") or res.get("skills") or []
            if isinstance(items, dict):
                items = items.get("skills", [])
            for s in items:
                name = s if isinstance(s, str) else s.get("name", str(s))
                self.list.addItem(name)
        self.set_status("Skills", bool(res.get("ok")))

    def _search(self) -> None:
        q = self.query.text().strip()
        res = self.call_tool("skills_match", query=q) if q else self.call_tool("skills_list")
        self.list.clear()
        if res.get("ok"):
            items = res.get("result") or res.get("matches") or []
            if isinstance(items, dict):
                items = items.get("matches", items.get("skills", []))
            for s in items:
                name = s if isinstance(s, str) else s.get("name", str(s))
                self.list.addItem(name)
        self.set_status("Recherche skills", bool(res.get("ok")))

    def _on_select(self) -> None:
        item = self.list.currentItem()
        if not item:
            return
        res = self.call_tool("skills_get", name=item.text())
        if res.get("ok"):
            body = res.get("result") or res.get("body") or ""
            self.body.setPlainText(body if isinstance(body, str) else json_dumps(body))
        else:
            self.body.setPlainText(self.format_user_result(res))

    def _toggle_adhd(self) -> None:
        self._adhd = not self._adhd
        try:
            from gaia_chat import GaiaAgent

            GaiaAgent().set_adhd_mode(self._adhd)  # type: ignore[attr-defined]
        except Exception:
            pass
        self.set_status(f"Mode ADHD {'ON' if self._adhd else 'OFF'}", True)
