"""Skills hub — vue simple + catalogue d'outils en lecture seule."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QListWidget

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
            [("Outils installés", self._refresh_tools), ("Mode ADHD", self._toggle_adhd)],
            tooltip_map={
                "📋 Tout lister": "Lister toutes les compétences",
                "🔍 Chercher": "Rechercher une compétence",
                "Outils installés": "Détecter nmap et autres outils (lecture seule)",
                "Mode ADHD": "Basculer le mode de focus ADHD",
            },
        )

        tools_label = QLabel("Outils système (lecture seule — aucune automatisation offensive)")
        tools_label.setObjectName("muted")
        self.body_layout.addWidget(tools_label)
        self.tools_list = QListWidget()
        self.tools_list.setMaximumHeight(140)
        self.body_layout.addWidget(self.tools_list)

        self.list = QListWidget()
        self.list.currentItemChanged.connect(self._on_select)
        self.body_layout.addWidget(self.list, 1)

        self.install_simple_result_area("Sélectionnez une compétence pour voir le détail.")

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
        self.present_result("Liste skills", res)
        self._refresh_tools()

    def _refresh_tools(self) -> None:
        try:
            from modules.installed_tools import detect_installed_tools

            report = detect_installed_tools()
        except Exception as exc:
            report = {"ok": False, "error": str(exc)}
        self.tools_list.clear()
        for outil in report.get("outils") or []:
            mark = "✓" if outil.get("installe") else "—"
            extra = " · info seule (offensif refusé)" if outil.get("offensive") else ""
            self.tools_list.addItem(f"{mark} {outil.get('name')}{extra}")
        self.present_result("Outils installés (lecture seule)", report)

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
        self.present_result("Recherche skills", res)

    def _on_select(self) -> None:
        item = self.list.currentItem()
        if not item:
            return
        res = self.call_tool("skills_get", name=item.text())
        self.present_result(item.text(), res)

    def _toggle_adhd(self) -> None:
        self._adhd = not self._adhd
        try:
            from gaia_chat import GaiaAgent

            GaiaAgent().set_adhd_mode(self._adhd)  # type: ignore[attr-defined]
        except Exception:
            pass
        self.set_status(f"Mode ADHD {'ON' if self._adhd else 'OFF'}", True)
