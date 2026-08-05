"""Skills hub — list/match/apply vendor skills + ADHD toggle."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QListWidget, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class SkillsPanel(BaseAppPanel):
    APP_ID = "skills"
    TITLE = "Skills"
    DESCRIPTION = "Hub Agent Skills (vendors + Gaia)."
    ICON = "🧩"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._adhd = False
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("Skills offline Trust-aware.")
        self.summary.setObjectName("muted")
        self.body_layout.addWidget(self.summary)

        row = QHBoxLayout()
        self.query = QLineEdit()
        self.query.setPlaceholderText("match…")
        row.addWidget(self.query, 1)
        for label, handler in [("Lister", self.refresh), ("Match", self._match), ("Jarvis", self._jarvis), ("ADHD", self._toggle_adhd)]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)

        self.list = QListWidget()
        self.list.currentItemChanged.connect(self._on_sel)
        self.body_layout.addWidget(self.list, 1)

        self.body = QPlainTextEdit()
        self.body.setReadOnly(True)
        self.body_layout.addWidget(self.body, 1)

    def refresh(self) -> None:
        from core.skills import list_skills
        res = list_skills()
        self.list.clear()
        for s in res.get("skills") or []:
            self.list.addItem(f"{s['name']} — {s.get('description', '')[:70]}")
        self.summary.setText(f"{res.get('count', 0)} skills | ADHD={'ON' if self._adhd else 'OFF'}")
        self.emit_preview(self.summary.text())

    def _match(self) -> None:
        from core.skills import match_skills
        res = match_skills(self.query.text().strip() or "agent", limit=8)
        self.list.clear()
        for h in res.get("hits") or []:
            self.list.addItem(f"{h['name']} — {h.get('description', '')[:70]}")
        self.body.setPlainText(json_dumps(res))

    def _jarvis(self) -> None:
        from core.skills import registry_status
        res = registry_status()
        j = res
        self.summary.setText(
            f"Jarvis: enabled={j.get('jarvis_enabled')} · "
            f"registre={j.get('jarvis_registry_count', 0)} · "
            f"chargées={j.get('jarvis_loaded_count', 0)} · "
            f"total={j.get('merged_count', 0)}"
        )
        self.body.setPlainText(json_dumps(res))
        self.emit_preview(self.summary.text())
        self.refresh()

    def _toggle_adhd(self) -> None:
        self._adhd = not self._adhd
        try:
            from gaia_chat import set_adhd_mode
            set_adhd_mode(self._adhd)
        except Exception:
            pass
        self.refresh()

    def _on_sel(self) -> None:
        row = self.list.currentRow()
        if row < 0:
            return
        name = self.list.currentItem().text().split(" — ")[0].strip()
        from core.skills import get_skill
        one = get_skill(name)
        self.body.setPlainText((one.get("body") or json_dumps(one))[:4000])
        self.emit_preview(f"Skill {name}")
