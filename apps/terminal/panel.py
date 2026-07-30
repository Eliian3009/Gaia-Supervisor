"""apps/terminal/panel.py — Shell outils (ToolRegistry)."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QLineEdit, QPlainTextEdit, QPushButton, QComboBox,
)

from apps.base import BaseAppPanel


class TerminalPanel(BaseAppPanel):
    APP_ID = "terminal"
    APP_TITLE = "Terminal"
    APP_DESCRIPTION = "Appeler n'importe quel outil du registre (catégorie / nom)"
    APP_ICON = "⚙"

    def build_ui(self):
        row = QHBoxLayout()
        self.cat = QComboBox()
        self.cat.addItem("(toutes)")
        self.tool = QComboBox()
        self.tool.setMinimumWidth(220)
        self.btn_reload = QPushButton("Lister")
        self.btn_reload.clicked.connect(self._reload_tools)
        row.addWidget(self.cat)
        row.addWidget(self.tool, 1)
        row.addWidget(self.btn_reload)
        self.body_layout.addLayout(row)

        self.args = QLineEdit()
        self.args.setPlaceholderText('args JSON optionnel  ex: {"ssid":"GaiaHome"}')
        self.body_layout.addWidget(self.args)

        self.btn_run = QPushButton("Exécuter")
        self.btn_run.clicked.connect(self._run)
        self.body_layout.addWidget(self.btn_run)

        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.body_layout.addWidget(self.out, 1)
        self.cat.currentIndexChanged.connect(self._fill_tools)
        self._reload_tools()

    def _reload_tools(self):
        reg = self._get_registry()
        self._by_cat = {}
        if reg is None:
            self.set_status("Registry indisponible", error=True)
            return
        self._by_cat = reg.list_by_category()
        self.cat.blockSignals(True)
        self.cat.clear()
        self.cat.addItem("(toutes)")
        for c in sorted(self._by_cat):
            self.cat.addItem(f"{c} ({len(self._by_cat[c])})")
        self.cat.blockSignals(False)
        self._fill_tools()
        self.set_status(f"{reg.count()} outils")

    def _fill_tools(self):
        self.tool.clear()
        idx = self.cat.currentIndex()
        if idx <= 0:
            names = []
            for tools in self._by_cat.values():
                names.extend(t.get("name") for t in tools)
            for n in sorted(set(names)):
                self.tool.addItem(n)
        else:
            # "cat (n)"
            label = self.cat.currentText().rsplit(" (", 1)[0]
            for t in self._by_cat.get(label, []):
                self.tool.addItem(t.get("name", "?"))

    def _run(self):
        import json
        name = self.tool.currentText().strip()
        if not name:
            self.set_status("Choisis un outil", error=True)
            return
        kwargs = {}
        raw = self.args.text().strip()
        if raw:
            try:
                kwargs = json.loads(raw)
                if not isinstance(kwargs, dict):
                    raise ValueError("args doit être un objet JSON")
            except Exception as e:
                self.set_status(f"JSON invalide: {e}", error=True)
                return
        r = self.call_tool(name, **kwargs)
        self.out.setPlainText(self.fmt_json(r))
        self.show_result(r, f"{name} exécuté")
