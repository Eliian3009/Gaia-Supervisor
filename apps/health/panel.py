"""Health app panel — vue simple : Diagnostiquer · Présence."""
from __future__ import annotations

from PyQt6.QtWidgets import QLabel, QListWidget

from apps.base import BaseAppPanel


class HealthPanel(BaseAppPanel):
    APP_ID = "health"
    TITLE = "Santé"
    DESCRIPTION = "Diagnostic PC, présence et télémétrie si disponible."
    ICON = "💚"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._nodes = []
        self._build_ui()

    def _build_ui(self) -> None:
        self.summary = QLabel("Diagnostic matériel en un clic.")
        self.summary.setObjectName("muted")
        self.summary.setWordWrap(True)
        self.body_layout.addWidget(self.summary)

        self.add_action_row(
            [("🔍 Diagnostiquer", self._diagnose), ("👤 Présence", self._presence)],
            [("Télémétrie", self._telemetry), ("Snapshot", self._snapshot), ("Stack OS", self._stack_os)],
            tooltip_map={
                "🔍 Diagnostiquer": "Lancer un diagnostic matériel",
                "👤 Présence": "Afficher le statut de présence",
                "Télémétrie": "Afficher le résumé de télémétrie",
                "Snapshot": "Capturer un instantané de santé",
                "Stack OS": "Afficher la pile du système d'exploitation Gaia",
            },
        )

        self.nodes_list = QListWidget()
        self.nodes_list.currentItemChanged.connect(self._on_node_selected)
        self.body_layout.addWidget(self.nodes_list, 1)

        self.install_simple_result_area("Cliquez « Diagnostiquer » ou demandez « Diagnostique mon PC ».")

    def _node_label(self, node: dict) -> str:
        name = node.get("name", "?")
        ip = node.get("ip", "?")
        state = node.get("state", "?")
        return f"{name}  {ip}  [{state}]"

    def _node_preview(self, node: dict) -> str:
        caps = node.get("capabilities") or {}
        lines = [
            f"Nœud : {node.get('name', '?')}",
            f"IP : {node.get('ip', '?')}",
            f"État : {node.get('state', '?')}",
        ]
        if caps:
            enabled = [k for k, v in caps.items() if v and k not in ("extra", "gpu", "cpu_cores", "ram_gb")]
            if enabled:
                lines.append(f"Capacités : {', '.join(enabled)}")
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
        summary = self.format_user_result(res)
        nested = res.get("result")
        if isinstance(nested, str) and nested.strip():
            summary = nested.strip()[:300]
        elif isinstance(nested, dict):
            summary = nested.get("summary") or nested.get("message") or summary
        if res.get("ok") and summary:
            res = {**res, "preview": summary}
        self.present_result(title, res)

    def _diagnose(self) -> None:
        try:
            from modules.gaia_rust_bridge import system_diagnostic

            rust = system_diagnostic()
            if rust.get("ok") and rust.get("backend") == "rust":
                self._show("Diagnostic matériel", rust)
                return
        except Exception:
            pass
        self._show("Diagnostic matériel", self.call_tool("diagnose"))

    def _presence(self) -> None:
        self._show("Présence", self.call_tool("get_status"))

    def _snapshot(self) -> None:
        self._show("Snapshot santé", self.call_tool("health_snapshot"))

    def _stack_os(self) -> None:
        res = self.call_tool("gaia_os_stack")
        summary = res.get("summary") or {}
        if res.get("ok") and summary:
            text = (
                f"Stack OS : {summary.get('ok', 0)} ok · "
                f"{summary.get('partial', 0)} partial · "
                f"{summary.get('sim', 0)} sim · HF={res.get('enabled')}"
            )
            res = {**res, "preview": text}
            self.summary.setText(text)
        self._show("Stack OS", res)

    def _telemetry(self) -> None:
        try:
            from modules.gaia_rust_bridge import system_telemetry

            rust = system_telemetry()
            if rust.get("ok"):
                self._show("Télémétrie", rust)
                return
        except Exception:
            pass
        try:
            import telemetry

            res = {"ok": True, "result": {"summary": telemetry.get_telemetry().get_summary()}}
        except Exception as exc:
            res = {"ok": False, "error": str(exc)}
        self._show("Télémétrie", res)
