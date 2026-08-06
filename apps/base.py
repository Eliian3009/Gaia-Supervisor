"""Base widgets and tool helpers for Gaia-Opal apps."""
from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path
from typing import Any, Callable

import bootstrap  # noqa: F401 - keep flat Gaia imports working
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

try:
    from PyQt6.QtWidgets import QPlainTextEdit
except ImportError:  # pragma: no cover
    QPlainTextEdit = None  # type: ignore


def simple_ui_enabled() -> bool:
    """Vue simplifiée des panneaux (défaut: activée)."""
    return os.environ.get("GAIA_SIMPLE_UI", "1") != "0"


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def _ensure_kernel_package() -> None:
    """Garantit que `kernel` se résout comme package (pas kernel/kernel.py).

    bootstrap peut placer `kernel/` en tête de sys.path ; on remet la racine
    repo en premier et on retire le dossier kernel/ du path pour éviter
    l'ombre du module kernel/kernel.py.
    """
    kernel_dir = str(ROOT / "kernel")
    while kernel_dir in sys.path:
        sys.path.remove(kernel_dir)
    for path in (ROOT, ROOT / "core", ROOT / "modules"):
        sp = str(path)
        if path.is_dir() and sp not in sys.path:
            sys.path.insert(0, sp)
        elif path.is_dir() and sys.path[0] != str(ROOT):
            # racine toujours en tête
            if sp == str(ROOT):
                sys.path.remove(sp)
                sys.path.insert(0, sp)


_ensure_kernel_package()

try:
    import gaia_common as gc
except Exception:  # pragma: no cover - only used if bootstrap is broken
    gc = None


def _ok(**data: Any) -> dict[str, Any]:
    if gc is not None and hasattr(gc, "ok"):
        return gc.ok(**data)
    return {"ok": True, **data}


def _err(message: Any, code: str | None = None) -> dict[str, Any]:
    if gc is not None and hasattr(gc, "err"):
        return gc.err(message, code=code)
    return {"ok": False, "error": str(message)[:160], **({"code": code} if code else {})}


def normalize_result(result: Any) -> dict[str, Any]:
    """Normalize legacy module results to the Gaia ok/err contract."""
    if isinstance(result, dict):
        if "ok" in result:
            return result
        if "error" in result:
            return _err(result.get("error"))
        return _ok(result=result)
    return _ok(result=result)


def _repair_registry_result(result: dict[str, Any]) -> dict[str, Any]:
    """Preserve registry success while unwrapping legacy {'error': ...} payloads."""
    if result.get("ok") and isinstance(result.get("result"), dict) and "error" in result["result"]:
        return _err(result["result"].get("error"))
    return result


_FALLBACKS: dict[str, tuple[str, str]] = {
    # Agenda
    "agenda_add": ("daily_agent", "agenda_add"),
    "agenda_list": ("daily_agent", "agenda_list"),
    "agenda_del": ("daily_agent", "agenda_del"),
    "agenda_toggle": ("daily_agent", "agenda_toggle"),
    "agenda_update": ("daily_agent", "agenda_update"),
    "agenda_due_now": ("daily_agent", "agenda_due_now"),
    "overview": ("smart_agenda", "overview"),
    # Health / presence / telemetry
    "diagnose": ("hardware_diag", "diagnose"),
    "get_status": ("presence", "get_status"),
    "health_snapshot": ("health_dash", "snapshot"),
    "telemetry_summary": ("telemetry", "get_telemetry"),
    # 3D / dreams
    "generate": ("gaia_3d", "generate"),
    "dream_cycle": ("gaia_dreams", "dream_cycle"),
    "dream_last": ("gaia_dreams", "dream_last"),
    "dream_all": ("gaia_dreams", "dream_all"),
    "illustrate": ("gaia_dreams_image", "illustrate"),
    # Files / archives
    "query": ("rag_docs", "query"),
    "index_docs": ("rag_docs", "index_docs"),
    "list_snapshots": ("archive_manager", "list_snapshots"),
    # Mail
    "test_connection": ("email_client", "test_connection"),
    "save_credentials": ("email_client", "save_credentials"),
    "draft": ("email_client", "draft"),
    "confirm_send": ("email_client", "confirm_send"),
    "list_messages": ("email_client", "list_messages"),
    "get_message": ("email_client", "get_message"),
    "delete_message": ("email_client", "delete_message"),
    "mark_read": ("email_client", "mark_read"),
    "unread_mail_count": ("email_client", "unread_mail_count"),
    "search_messages": ("email_client", "search_messages"),
    # OAuth v1.1
    "oauth_start": ("oauth_qr", "start"),
    "oauth_poll": ("oauth_qr", "poll"),
    "oauth_status": ("oauth_qr", "status"),
    "oauth_revoke": ("oauth_qr", "revoke"),
    "graph_status": ("oauth_graph", "status"),
    "graph_send_draft": ("oauth_graph", "send_draft"),
    "graph_list_messages": ("oauth_graph", "list_messages"),
    "graph_get_message": ("oauth_graph", "get_message"),
    "graph_delete_message": ("oauth_graph", "delete_message"),
    "graph_profile": ("oauth_graph", "profile"),
    "graph_mark_read": ("oauth_graph", "mark_read"),
    "graph_unread_count": ("oauth_graph", "unread_count"),
    "graph_list_folders": ("oauth_graph", "list_folders"),
    "graph_reply": ("oauth_graph", "reply_message"),
    "graph_forward": ("oauth_graph", "forward_message"),
    "graph_search": ("oauth_graph", "search_messages"),
    "graph_list_attachments": ("oauth_graph", "list_attachments"),
    "graph_sync_drafts": ("oauth_graph", "sync_graph_drafts_to_local"),
    # Domotic / GitHub / devices
    "list_devices": ("domotic", "list_devices"),
    "toggle": ("domotic", "toggle"),
    "search_repos": ("github_search", "search_repos"),
    "repo_info": ("github_search", "repo_info"),
    "list_audio_devices": ("devices", "list_audio_devices"),
    "speak": ("voice_engine", "speak"),
    "list_cameras": ("devices", "list_cameras"),
    "recommended_threshold": ("face_config", "recommended_threshold"),
    # Network aliases expected by Gaia-Opal.
    "wifi_scan": ("network_devices", "wifi_networks"),
    "wifi_status": ("network_devices", "wifi_status"),
    "wifi_connect": ("network_devices", "wifi_connect"),
    "wifi_disconnect": ("network_devices", "wifi_disconnect"),
    "wifi_networks": ("network_devices", "wifi_networks"),
    "bt_scan": ("bluetooth_devices", "bt_scan"),
    "bt_status": ("bluetooth_devices", "bt_status"),
    "bt_pair": ("bluetooth_devices", "bt_pair"),
    "bt_sync": ("bluetooth_devices", "bt_sync"),
    "bt_connect": ("bluetooth_devices", "bt_connect"),
    "bt_disconnect": ("bluetooth_devices", "bt_disconnect"),
    # HF Spaces (cloud opt-in v2.0 — hf_spaces_enabled)
    "hf_ocr": ("hf_spaces_tools", "hf_ocr"),
    "hf_mesh_3d": ("hf_spaces_tools", "hf_mesh_3d"),
    "hf_scene_describe": ("hf_spaces_tools", "hf_scene_describe"),
    "hf_transcribe": ("hf_spaces_tools", "hf_transcribe"),
    "hf_tts": ("hf_spaces_tools", "hf_tts"),
    "hf_image_gen": ("hf_spaces_tools", "hf_image_gen"),
    "hf_image_edit": ("hf_spaces_tools", "hf_image_edit"),
    "hf_image_upscale": ("hf_spaces_tools", "hf_image_upscale"),
    "hf_image_edit_fast": ("hf_spaces_tools", "hf_image_edit_fast"),
    "hf_trace_donate": ("hf_spaces_tools", "hf_trace_donate"),
    "gaia_os_stack": ("hf_spaces_tools", "gaia_os_stack"),
    "hf_spaces_status": ("hf_spaces_tools", "status"),
    # Task canvas v2.1 (mémoire court terme agent)
    "task_canvas_status": ("task_canvas", "status"),
    "task_canvas_mermaid": ("task_canvas", "compress_for_context"),
    "task_canvas_load_ref": ("task_canvas", "load_ref"),
    "memory_layers": ("task_canvas", "memory_layers"),
}


def _resolve_fallback(name: str) -> tuple[str, str] | None:
    clean = name.strip()
    if clean in _FALLBACKS:
        return _FALLBACKS[clean]
    short = clean.split(".")[-1]
    if short in _FALLBACKS:
        return _FALLBACKS[short]
    if short.startswith("agenda_"):
        return ("daily_agent", short)
    if short.startswith("dream_"):
        return ("gaia_dreams", short)
    if short.startswith("wifi_"):
        return ("network_devices", "wifi_networks" if short == "wifi_scan" else short)
    if short.startswith("bt_"):
        return ("bluetooth_devices", short)
    # Trust=0: never resolve arbitrary "module.function" (RCE / local escape).
    return None


def _import_module(module_name: str):
    try:
        return importlib.import_module(module_name)
    except Exception:
        if not module_name.startswith("modules."):
            return importlib.import_module(f"modules.{module_name}")
        raise


def _call_module_fallback(name: str, **kwargs: Any) -> dict[str, Any]:
    target = _resolve_fallback(name)
    if not target:
        return _err(f"outil '{name}' inconnu", code="tool_not_found")
    module_name, func_name = target
    try:
        mod = _import_module(module_name)
    except Exception as exc:
        if module_name == "bluetooth_devices":
            try:
                nd = _import_module("network_devices")
                if func_name in ("bt_scan", "bt_status"):
                    return normalize_result({"devices": nd.bluetooth_devices()})
            except Exception:
                pass
        return _err(f"{module_name}: {exc}")
    fn = getattr(mod, func_name, None)
    if not callable(fn) and module_name == "network_devices" and func_name == "wifi_scan":
        fn = getattr(mod, "wifi_networks", None)
    if not callable(fn):
        return _err(f"{module_name}.{func_name} indisponible", code="tool_not_found")
    try:
        return normalize_result(fn(**kwargs))
    except TypeError:
        return normalize_result(fn())
    except Exception as exc:
        return _err(exc)


class BaseAppPanel(QWidget):
    """Shared Gaia-Opal panel frame with header, status and tool dispatch."""

    APP_ID = "base"
    TITLE = "Application"
    DESCRIPTION = ""
    ICON = "□"

    preview_requested = pyqtSignal(str)
    open_app_requested = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._build_shell()

    def _build_shell(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(10)

        header = QFrame()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(4)

        title_row = QHBoxLayout()
        self.title_label = QLabel(f"{self.ICON} {self.TITLE}")
        self.title_label.setObjectName("title")
        title_row.addWidget(self.title_label)
        title_row.addStretch()
        self.refresh_btn = QPushButton("Rafraîchir")
        self.refresh_btn.clicked.connect(self.refresh)
        title_row.addWidget(self.refresh_btn)
        header_layout.addLayout(title_row)

        self.description_label = QLabel(self.DESCRIPTION)
        self.description_label.setObjectName("muted")
        self.description_label.setWordWrap(True)
        header_layout.addWidget(self.description_label)

        self.status_label = QLabel("Prêt.")
        self.status_label.setObjectName("status")
        header_layout.addWidget(self.status_label)
        root.addWidget(header)

        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(8)
        root.addWidget(self.body, 1)

    def install_simple_result_area(self, placeholder: str = "Le résultat s'affichera ici en français simple.") -> None:
        """Zone résultat lisible + détails techniques repliables."""
        self.friendly_result = QLabel(placeholder)
        self.friendly_result.setObjectName("friendly_result")
        self.friendly_result.setWordWrap(True)
        self.friendly_result.setMinimumHeight(48)
        self.friendly_result.setStyleSheet(
            "QLabel#friendly_result { background:#141a20; border:1px solid #2a3548; "
            "border-radius:8px; padding:12px; color:#e2e8f0; font-size:13px; }"
        )
        self.body_layout.addWidget(self.friendly_result, 1)

        toggle_row = QHBoxLayout()
        self.details_btn = QPushButton("▸ Détails techniques")
        self.details_btn.setCheckable(True)
        self.details_btn.setFlat(True)
        self.details_btn.setStyleSheet("color:#64748b; font-size:11px; text-align:left;")
        self.details_btn.toggled.connect(self._toggle_details)
        toggle_row.addWidget(self.details_btn)
        toggle_row.addStretch()
        self.body_layout.addLayout(toggle_row)

        self.detail_output = QPlainTextEdit()
        self.detail_output.setReadOnly(True)
        self.detail_output.setVisible(False)
        self.detail_output.setMaximumHeight(140)
        self.detail_output.setStyleSheet("font-family:monospace; font-size:10px;")
        self.body_layout.addWidget(self.detail_output)

    def _toggle_details(self, visible: bool) -> None:
        self.detail_output.setVisible(visible)
        self.details_btn.setText("▾ Détails techniques" if visible else "▸ Détails techniques")

    def present_result(self, title: str, res: dict) -> None:
        """Affiche un résultat lisible (vue simple) + JSON repliable."""
        summary = self.format_user_result(res)
        if hasattr(self, "friendly_result"):
            self.friendly_result.setText(summary)
        if hasattr(self, "detail_output"):
            self.detail_output.setPlainText(json_dumps(res))
        self.set_status(title, bool(res.get("ok")))
        if summary:
            self.emit_preview(f"{title}\n{summary}")

    def add_action_row(
        self,
        primary: list[tuple[str, Callable[[], None]]],
        advanced: list[tuple[str, Callable[[], None]]] | None = None,
    ) -> None:
        """Barre d'actions : primaires visibles, avancées en second rang."""
        row = QHBoxLayout()
        for i, (label, handler) in enumerate(primary):
            btn = QPushButton(label)
            if i == 0:
                btn.setObjectName("primary")
            btn.clicked.connect(handler)
            row.addWidget(btn)
        row.addStretch()
        self.body_layout.addLayout(row)

        adv = advanced or []
        if not adv:
            return
        adv_row = QHBoxLayout()
        adv_lbl = QLabel("Plus d'options")
        adv_lbl.setStyleSheet("color:#64748b; font-size:10px;")
        adv_row.addWidget(adv_lbl)
        for label, handler in adv:
            btn = QPushButton(label)
            btn.setObjectName("secondary")
            btn.setStyleSheet(
                "QPushButton#secondary { background:#1c2430; color:#8896a8; "
                "border:1px solid #2a3548; border-radius:6px; padding:4px 8px; font-size:11px; }"
            )
            btn.clicked.connect(handler)
            adv_row.addWidget(btn)
        adv_row.addStretch()
        wrap = QWidget()
        wrap.setLayout(adv_row)
        wrap.setVisible(not simple_ui_enabled() or len(adv) <= 2)
        if simple_ui_enabled() and len(adv) > 2:
            wrap.setVisible(False)
            self._advanced_wrap = wrap
            toggle = QPushButton("＋ Options avancées")
            toggle.setFlat(True)
            toggle.setStyleSheet("color:#5eead4; font-size:11px;")
            toggle.clicked.connect(lambda: wrap.setVisible(not wrap.isVisible()))
            self.body_layout.addWidget(toggle)
        self.body_layout.addWidget(wrap)

    def set_status(self, text: str, ok: bool | None = None) -> None:
        prefix = "OK" if ok is True else "ERR" if ok is False else "Info"
        self.status_label.setText(f"{prefix}: {text}")
        try:
            from core.action_log import log_action

            log_action(self.APP_ID, "set_status", ok=ok, detail=text)
        except Exception:
            pass

    def refresh(self) -> None:
        self.set_status("Rafraîchi.")

    def call_tool(self, name: str, **kwargs: Any) -> dict[str, Any]:
        _ensure_kernel_package()
        try:
            from core.action_log import log_action

            log_action(self.APP_ID, f"call_tool:{name}", detail=str(kwargs)[:300])
        except Exception:
            pass
        try:
            from kernel.tool import get_tool_registry

            registry = get_tool_registry()
            result = _repair_registry_result(registry.call(name.split(".")[-1], **kwargs))
            if isinstance(result, dict) and result.get("ok"):
                return result
            fallback = _call_module_fallback(name, **kwargs)
            return fallback if fallback.get("ok") else result
        except Exception:
            return _call_module_fallback(name, **kwargs)

    def emit_preview(self, text: str, kind: str = "text") -> None:
        """Push human-readable text to the main window preview pane."""
        self.preview_requested.emit(str(text))
        # Prefer signal wiring from GaiaOpalWindow; direct call only as fallback
        # when the panel is not yet parented under the main window.
        receivers = 0
        try:
            receivers = self.receivers(self.preview_requested)
        except Exception:
            receivers = 0
        if receivers:
            return
        win = self.window()
        preview = getattr(win, "preview", None)
        if preview is not None and hasattr(preview, "show_content"):
            preview.show_content(text, kind)

    def format_user_result(self, res: Any) -> str:
        """Short human summary from a Gaia ok/err tool payload."""
        if not isinstance(res, dict):
            return str(res)
        if not res.get("ok"):
            err = res.get("error") or res.get("message") or "Erreur"
            code = res.get("code")
            return f"Erreur ({code}): {err}" if code else str(err)
        if res.get("preview"):
            return str(res["preview"])
        nested = res.get("result")
        data: dict[str, Any] = dict(nested) if isinstance(nested, dict) else {}
        for key, value in res.items():
            if key not in ("ok", "result") and key not in data:
                data[key] = value
        if data.get("connected") is not None and "ssid" in data:
            if data.get("connected") and data.get("ssid"):
                parts = [f"Connecté à {data['ssid']}"]
                if data.get("signal") is not None:
                    parts.append(f"({data['signal']}%)")
                if data.get("backend"):
                    parts.append(f"[{data['backend']}]")
                return " ".join(parts)
            backend = data.get("backend")
            return f"Non connecté{f' [{backend}]' if backend else ''}"
        if "paired_count" in data or "connected_devices" in data:
            connected = data.get("connected_devices") or []
            if connected:
                names = ", ".join(
                    d.get("name", str(d)) if isinstance(d, dict) else str(d)
                    for d in connected[:3]
                )
                return f"Bluetooth connecte: {names}"
            paired = data.get("paired_count", 0)
            backend = data.get("backend", "")
            suffix = f" [{backend}]" if backend else ""
            return f"Bluetooth : {paired} appareil(s) appairé(s){suffix}"
        if "sent_to" in data:
            return f"Envoye a {data['sent_to']}"
        if "nodes" in data and "online" in data:
            return f"Cluster: {data['online']}/{data['nodes']} noeuds en ligne"
        if isinstance(nested, list):
            return f"{len(nested)} element(s)"
        if isinstance(nested, str):
            return nested[:200]
        if data:
            return ", ".join(f"{k}={v}" for k, v in list(data.items())[:4])
        return "OK"


def json_dumps(data: Any) -> str:
    import json

    return json.dumps(data, indent=2, ensure_ascii=False, default=str)


def selected_text(list_widget) -> str:
    item = list_widget.currentItem()
    return item.text() if item else ""

