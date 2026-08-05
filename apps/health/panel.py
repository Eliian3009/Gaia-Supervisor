"""Health app panel."""
from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QPlainTextEdit, QPushButton

from apps.base import BaseAppPanel, json_dumps


class HealthPanel(BaseAppPanel):
    APP_ID = "health"
    TITLE = "Santé"
    DESCRIPTION = "Diagnostic matériel, présence et télémétrie si disponible."
    ICON = "💚"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._nodes = []
        self._last_result = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("Sélectionnez un nœud ou lancez un diagnostic.")
        self.summary.setObjectName("muted")
        self.summary.setWordWrap(True)
        self.body_layout.addWidget(self.summary)

        self.nodes_list = QListWidget()
        self.nodes_list.currentItemChanged.connect(self._on_node_selected)
        self.body_layout.addWidget(self.nodes_list, 1)

        row = QHBoxLayout()
        for label, handler in [
            ("Diagnose", self._diagnose),
            ("Presence", self._presence),
            ("Telemetry", self._telemetry),
            ("Snapshot santé", self._snapshot),
            ("Stack OS", self._stack_os),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.body_layout.addLayout(row)

        bottom = QHBoxLayout()
        self.brut_btn = QPushButton("Brut")
        self.brut_btn.setCheckable(True)
        self.brut_btn.toggled.connect(self._toggle_brut)
        bottom.addWidget(self.brut_btn)
        bottom.addStretch()
        self.body_layout.addLayout(bottom)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setVisible(False)
        self.output.setMaximumHeight(100)
        self.body_layout.addWidget(self.output)

    def _toggle_brut(self, visible: bool) -> None:
        self.output.setVisible(visible)
        if visible and self._last_result is not None:
            self.output.setPlainText(json_dumps(self._last_result))

    def _store_result(self, res: dict) -> None:
        self._last_result = res
        if self.brut_btn.isChecked():
            self.output.setPlainText(json_dumps(res))

    def _node_label(self, node: dict) -> str:
        name = node.get("name", "?")
        ip = node.get("ip", "?")
        state = node.get("state", "?")
        role = node.get("role", "?")
        return f"{name}  {ip}  [{role}]  {state}"

    def _node_preview(self, node: dict) -> str:
        caps = node.get("capabilities") or {}
        lines = [
            f"Noeud: {node.get('name', '?')}",
            f"IP: {node.get('ip', '?')}",
            f"Role: {node.get('role', '?')}",
            f"État : {node.get('state', '?')}",
        ]
        if caps:
            enabled = [k for k, v in caps.items() if v and k not in ("extra", "gpu", "cpu_cores", "ram_gb")]
            if enabled:
                lines.append(f"Capacites: {', '.join(enabled)}")
        return "\n".join(lines)

    def _load_nodes(self) -> None:
        self.nodes_list.clear()
        self._nodes = []
        try:
            from kernel.node import get_node_registry

            status = get_node_registry().status()
            self._nodes = status.get("list") or []
            online = status.get("online", 0)
            total = status.get("nodes", len(self._nodes))
            self.summary.setText(f"Cluster : {online}/{total} nœud(s) en ligne.")
        except Exception as exc:
            self.summary.setText(f"Registre nœuds indisponible : {exc}")
            return
        for node in self._nodes:
            if isinstance(node, dict):
                self.nodes_list.addItem(self._node_label(node))
            else:
                self.nodes_list.addItem(str(node))

    def _on_node_selected(self) -> None:
        row = self.nodes_list.currentRow()
        if row < 0 or row >= len(self._nodes):
            return
        node = self._nodes[row]
        if isinstance(node, dict):
            self.emit_preview(self._node_preview(node))

    def refresh(self) -> None:
        self._load_nodes()
        self._diagnose()

    def _show(self, title: str, res: dict) -> None:
        self._store_result(res)
        summary = self.format_user_result(res)
        nested = res.get("result")
        if isinstance(nested, str) and nested.strip():
            summary = nested.strip()[:300]
        elif isinstance(nested, dict):
            summary = nested.get("summary") or nested.get("message") or summary
        if res.get("ok"):
            self.summary.setText(f"{title}: {summary}")
        else:
            self.summary.setText(summary)
        self.set_status(title, bool(res.get("ok")))
        if summary:
            self.emit_preview(f"{title}\n{summary}")

    def _diagnose(self) -> None:
        self._show("Diagnostic materiel", self.call_tool("diagnose"))

    def _presence(self) -> None:
        self._show("Presence", self.call_tool("get_status"))

    def _snapshot(self) -> None:
        self._show("Snapshot sante", self.call_tool("health_snapshot"))

    def _stack_os(self) -> None:
        res = self.call_tool("gaia_os_stack")
        summary = res.get("summary") or {}
        if res.get("ok") and summary:
            self.summary.setText(
                f"Stack OS: {summary.get('ok', 0)} ok · "
                f"{summary.get('partial', 0)} partial · "
                f"{summary.get('sim', 0)} sim · HF={res.get('enabled')}"
            )
        self._store_result(res)
        self.set_status("Stack OS", bool(res.get("ok")))

    def _telemetry(self) -> None:
        try:
            import telemetry

            res = {"ok": True, "result": {"summary": telemetry.get_telemetry().get_summary()}}
        except Exception as exc:
            res = {"ok": False, "error": str(exc)}
        self._show("Telemetry", res)
