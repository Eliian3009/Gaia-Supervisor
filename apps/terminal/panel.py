"""Tool terminal app panel."""
from __future__ import annotations

import json

from PyQt6.QtWidgets import QHBoxLayout, QLineEdit, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class TerminalPanel(BaseAppPanel):
    APP_ID = "terminal"
    TITLE = "Terminal"
    DESCRIPTION = "Appel arbitraire d'un outil ToolRegistry avec arguments JSON."
    ICON = "⚙"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        row = QHBoxLayout()
        self.tool_name = QLineEdit()
        self.tool_name.setPlaceholderText("nom_outil")
        row.addWidget(self.tool_name)
        run = QPushButton("Exécuter")
        run.clicked.connect(self._run)
        row.addWidget(run)
        self.brut_btn = QPushButton("Brut JSON")
        self.brut_btn.setCheckable(True)
        row.addWidget(self.brut_btn)
        self.body_layout.addLayout(row)
        self.args = QPlainTextEdit()
        self.args.setPlaceholderText('{"arg": "valeur"}')
        self.args.setMaximumHeight(120)
        self.body_layout.addWidget(self.args)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.body_layout.addWidget(self.output, 1)
        self._last_res = None

    # Sortie Trust=0 : pas d'envoi mail ni forçage réseau depuis le terminal brut.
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
                raise ValueError("Les arguments doivent etre un objet JSON")
        except Exception as exc:
            self.output.setPlainText(str(exc))
            self.set_status("JSON invalide", False)
            return
        name = self.tool_name.text().strip()
        if (
            not name
            or "." in name
            or name in self._BLOCKED_TOOLS
            or name.startswith(("os.", "sys.", "subprocess"))
        ):
            self.output.setPlainText(
                "Outil refuse (Trust=0): pas de module.function, force, "
                "mail/wifi/bt mutatif ni shell depuis le Terminal."
            )
            self.set_status("Outil bloque", False)
            return
        if "force" in kwargs or "confirm_token" in kwargs:
            self.output.setPlainText(
                "Parametres force/confirm_token interdits depuis le Terminal (Trust=0). "
                "Utilisez l'app Network / Mail (dialogue)."
            )
            self.set_status("force bloque", False)
            return
        res = self.call_tool(name, **kwargs)
        self._last_res = res
        if self.brut_btn.isChecked():
            self.output.setPlainText(json_dumps(res))
            self.set_status(self.format_user_result(res), bool(res.get("ok")))
            self.emit_preview(self.format_user_result(res))
        else:
            self.show_tool_result(res, title=f"Outil {name}", output=self.output)
