"""Tool terminal app panel."""
from __future__ import annotations

import json

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel


class TerminalPanel(BaseAppPanel):
    APP_ID = "terminal"
    TITLE = "Terminal"
    DESCRIPTION = "Appel d'un outil ToolRegistry avec arguments JSON (mode technique)."
    ICON = "⚙"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_action_row([("▶ Exécuter", self._run)], [],
                            tooltip_map={"▶ Exécuter": "Exécuter l'outil avec les arguments fournis"})
        row = QHBoxLayout()
        self.tool_name = QLineEdit()
        self.tool_name.setPlaceholderText("nom_outil")
        row.addWidget(self.tool_name, 1)
        self.body_layout.addLayout(row)
        self.args = QPlainTextEdit()
        self.args.setPlaceholderText('{"arg": "valeur"}')
        self.args.setMaximumHeight(100)
        self.body_layout.addWidget(self.args)
        self.install_simple_result_area("Résultat de l'outil — JSON technique en détails.")

    _BLOCKED_TOOLS = frozenset({
        "confirm_send",
        "mail_confirm_send",
        "delete_message",
        "wifi_connect",
        "wifi_disconnect",
        "bt_pair",
        "bt_connect",
        "bt_disconnect",
        "openship_deploy",
        "orca_spawn",
        "os.system",
        "os.popen",
        "os.getcwd",
        "subprocess",
    })

    def _run(self) -> None:
        try:
            kwargs = json.loads(self.args.toPlainText() or "{}")
            if not isinstance(kwargs, dict):
                raise ValueError("Les arguments doivent être un objet JSON")
        except Exception as exc:
            self.present_result("JSON invalide", {"ok": False, "error": str(exc)})
            return
        name = self.tool_name.text().strip()
        if (
            not name
            or "." in name
            or name in self._BLOCKED_TOOLS
            or name.startswith(("os.", "sys.", "subprocess"))
        ):
            self.present_result(
                "Outil bloqué",
                {
                    "ok": False,
                    "error": "Trust=0 — pas de shell/mail/wifi/bt mutatif depuis le Terminal.",
                },
            )
            return
        if "force" in kwargs or "confirm_token" in kwargs:
            self.present_result(
                "Paramètres refusés",
                {"ok": False, "error": "force/confirm_token interdits (Trust=0)."},
            )
            return
        res = self.call_tool(name, **kwargs)
        self.present_result(name, res)
