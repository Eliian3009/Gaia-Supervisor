"""Base widgets and tool helpers for Gaia-Opal apps."""
from __future__ import annotations

import importlib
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
    "draft": ("email_client", "draft"),
    "confirm_send": ("email_client", "confirm_send"),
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
}


def _resolve_fallback(name: str) -> tuple[str, str] | None:
    clean = name.strip()
    if clean in _FALLBACKS:
        return _FALLBACKS[clean]
    # Trust=0: refuse explicit arbitrary "module.function" and os.* local escapes.
    if "." in clean:
        return None
    short = clean
    if short.startswith("agenda_"):
        return ("daily_agent", short)
    if short.startswith("dream_"):
        return ("gaia_dreams", short)
    if short.startswith("wifi_"):
        return ("network_devices", "wifi_networks" if short == "wifi_scan" else short)
    if short.startswith("bt_"):
        return ("bluetooth_devices", short)
    if short.startswith("os.") or clean.lower().startswith("os."):
        return None
    # Trust=0: never resolve arbitrary module.function (RCE / local escape).
    return None


def _import_module(module_name: str):
    try:
        return importlib.import_module(module_name)
    except Exception:
        if not module_name.startswith("modules."):
            return importlib.import_module(f"modules.{module_name}")
        raise


def _call_module_fallback(tool_name: str, /, **kwargs: Any) -> dict[str, Any]:
    """Fallback module call. `tool_name` positional-only (kwargs may include name=)."""
    target = _resolve_fallback(tool_name)
    if not target:
        return _err(f"outil '{tool_name}' inconnu", code="tool_not_found")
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
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.refresh)
        title_row.addWidget(self.refresh_btn)
        header_layout.addLayout(title_row)

        self.description_label = QLabel(self.DESCRIPTION)
        self.description_label.setObjectName("muted")
        self.description_label.setWordWrap(True)
        header_layout.addWidget(self.description_label)

        self.status_label = QLabel("Pret.")
        self.status_label.setObjectName("status")
        header_layout.addWidget(self.status_label)
        root.addWidget(header)

        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(8)
        root.addWidget(self.body, 1)

    def set_status(self, text: str, ok: bool | None = None) -> None:
        prefix = "OK" if ok is True else "ERR" if ok is False else "Info"
        self.status_label.setText(f"{prefix}: {text}")

    def refresh(self) -> None:
        self.set_status("Rafraichi.")

    def call_tool(self, tool_name: str, /, **kwargs: Any) -> dict[str, Any]:
        """Dispatch tool by name. positional-only avoids clash with tool arg `name=`."""
        _ensure_kernel_package()
        clean = str(tool_name or "").strip()
        try:
            from kernel.tool import get_tool_registry

            registry = get_tool_registry()
            result = _repair_registry_result(registry.call(clean.split(".")[-1], **kwargs))
            if isinstance(result, dict) and result.get("ok"):
                return result
            fallback = _call_module_fallback(clean, **kwargs)
            return fallback if fallback.get("ok") else result
        except Exception:
            return _call_module_fallback(clean, **kwargs)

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
        return format_user_result(res)

    def format_user_detail(self, res: Any) -> str:
        return format_user_detail(res)

    def show_tool_result(
        self,
        res: Any,
        *,
        title: str | None = None,
        output: Any | None = None,
        preview: bool = True,
    ) -> str:
        """Status + detail humain (+ preview). Pas de JSON brut par defaut."""
        summary = format_user_result(res)
        ok = bool(isinstance(res, dict) and res.get("ok"))
        status = f"{title} — {summary}" if title else summary
        self.set_status(status, ok)
        detail = format_user_detail(res)
        if title:
            detail = f"## {title}\n{detail}"
        if output is not None and hasattr(output, "setPlainText"):
            output.setPlainText(detail)
        if preview:
            self.emit_preview(detail if len(detail) <= 900 else summary)
        return summary


def _bytes_gb(value: Any) -> str:
    try:
        return f"{float(value) / (1024 ** 3):.1f} Go"
    except Exception:
        return str(value)


def _humanize_value(value: Any, *, indent: int = 0, max_items: int = 40) -> str:
    """Serialize nested tool payloads into readable French lines (not JSON)."""
    pad = "  " * indent
    if value is None:
        return f"{pad}(vide)"
    if isinstance(value, bool):
        return f"{pad}{'oui' if value else 'non'}"
    if isinstance(value, (int, float)):
        return f"{pad}{value}"
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return f"{pad}(vide)"
        return "\n".join(f"{pad}{line}" for line in text.splitlines())
    if isinstance(value, list):
        if not value:
            return f"{pad}(liste vide)"
        lines: list[str] = []
        for i, item in enumerate(value[:max_items]):
            if isinstance(item, dict):
                label = (
                    item.get("name")
                    or item.get("texte")
                    or item.get("ssid")
                    or item.get("entity_id")
                    or item.get("id")
                    or item.get("title")
                    or f"#{i + 1}"
                )
                lines.append(f"{pad}- {label}")
                for key in (
                    "desc",
                    "description",
                    "stars",
                    "url",
                    "heure",
                    "categorie",
                    "state",
                    "addr",
                    "signal",
                    "path",
                    "stl",
                    "file",
                    "note",
                ):
                    if item.get(key) not in (None, "", []):
                        lines.append(f"{pad}    {key}: {item[key]}")
                if item.get("fait") is True:
                    lines.append(f"{pad}    fait: oui")
            else:
                lines.append(f"{pad}- {item}")
        if len(value) > max_items:
            lines.append(f"{pad}… +{len(value) - max_items} autre(s)")
        return "\n".join(lines)
    if isinstance(value, dict):
        # Domain shortcuts
        if "platform" in value and "cpu" in value:
            plat = value.get("platform") or {}
            cpu = value.get("cpu") or {}
            ram = value.get("ram") or {}
            disk = value.get("disk") or {}
            lines = [
                f"{pad}Systeme: {plat.get('system', '?')} {plat.get('release', '')}".rstrip(),
                f"{pad}Python: {plat.get('python', '?')}",
                f"{pad}CPU: {cpu.get('processor', '?')} — {cpu.get('logical_cores', '?')} coeurs",
            ]
            if ram.get("total") is not None:
                lines.append(f"{pad}RAM totale: {_bytes_gb(ram.get('total'))}")
            if disk.get("free") is not None:
                lines.append(f"{pad}Disque libre: {_bytes_gb(disk.get('free'))} ({disk.get('path', '/')})")
            return "\n".join(lines)
        if "etat" in value or ("score" in value and "systems" in value):
            lines = [
                f"{pad}Etat: {value.get('etat', '?')}  score={value.get('score', '?')}",
                f"{pad}Hors-ligne: {'oui' if value.get('offline') else 'non'}",
            ]
            systems = value.get("systems") or {}
            if isinstance(systems, dict):
                for name, info in systems.items():
                    if isinstance(info, dict):
                        ok = info.get("ok")
                        flag = "OK" if ok else ("—" if ok is None else "KO")
                        note = info.get("note") or info.get("entries") or info.get("devices")
                        extra = f" ({note})" if note not in (None, "") else ""
                        lines.append(f"{pad}- {name}: {flag}{extra}")
                    else:
                        lines.append(f"{pad}- {name}: {info}")
            return "\n".join(lines)
        if "total" in value and ("sans_heure" in value or "dus_maintenant" in value):
            lines = [f"{pad}Total entrees: {value.get('total', 0)}"]
            if value.get("prochain"):
                lines.append(f"{pad}Prochain: {value.get('prochain')}")
            sans = value.get("sans_heure") or []
            if sans:
                lines.append(f"{pad}Sans heure ({len(sans)}): " + ", ".join(str(x) for x in sans[:8]))
            dus = value.get("dus_maintenant") or []
            if dus:
                lines.append(f"{pad}Dus maintenant: {len(dus)}")
            return "\n".join(lines)
        if "mics" in value or "speakers" in value:
            lines = []
            for group in ("mics", "speakers"):
                items = value.get(group) or []
                lines.append(f"{pad}{group} ({len(items)}):")
                for dev in items[:20]:
                    if isinstance(dev, dict):
                        lines.append(f"{pad}  #{dev.get('index')} {dev.get('name', '')}")
                    else:
                        lines.append(f"{pad}  {dev}")
            return "\n".join(lines)
        if "devices" in value and "configured" in value:
            devices = value.get("devices") or []
            lines = [
                f"{pad}Configure: {'oui' if value.get('configured') else 'non'}",
                f"{pad}Appareils: {len(devices)}",
            ]
            if value.get("note"):
                lines.append(f"{pad}Note: {value.get('note')}")
            if devices:
                lines.append(_humanize_value(devices, indent=indent))
            return "\n".join(lines)
        if value.get("stl") or value.get("path") or value.get("file"):
            lines = [f"{pad}Fichier: {value.get('stl') or value.get('path') or value.get('file')}"]
            for key in ("volume", "verts", "name", "shape", "message", "error"):
                if value.get(key) not in (None, ""):
                    lines.append(f"{pad}{key}: {value[key]}")
            return "\n".join(lines)
        if "text" in value and len(value) <= 6:
            body = str(value.get("text") or "").strip()
            meta = [f"{pad}{k}: {v}" for k, v in value.items() if k != "text" and v not in (None, "")]
            return "\n".join(meta + ([body] if body else []))
        # Generic dict
        lines = []
        for key, item in list(value.items())[:30]:
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}{key}:")
                lines.append(_humanize_value(item, indent=indent + 1))
            else:
                lines.append(f"{pad}{key}: {item}")
        if len(value) > 30:
            lines.append(f"{pad}… +{len(value) - 30} champ(s)")
        return "\n".join(lines)
    return f"{pad}{value}"


def format_user_result(res: Any) -> str:
    """Short human summary from a Gaia ok/err tool payload."""
    if not isinstance(res, dict):
        return str(res)
    if not res.get("ok"):
        err = res.get("error") or res.get("message") or "Erreur"
        code = res.get("code")
        if code == "needs_confirm_token":
            return "Jeton Trust=0 requis : cochez Forcer, puis confirmez Oui."
        if code == "needs_confirm":
            return str(err)
        return f"Erreur ({code}): {err}" if code else str(err)
    if res.get("preview"):
        return str(res["preview"]).splitlines()[0][:200]
    nested = res.get("result")
    data: dict[str, Any] = dict(nested) if isinstance(nested, dict) else {}
    for key, value in res.items():
        if key not in ("ok", "result") and key not in data:
            data[key] = value
    if data.get("connected") is not None and "ssid" in data:
        if data.get("connected") and data.get("ssid"):
            parts = [f"Connecte a {data['ssid']}"]
            if data.get("signal") is not None:
                parts.append(f"({data['signal']}%)")
            if data.get("backend"):
                parts.append(f"[{data['backend']}]")
            return " ".join(parts)
        backend = data.get("backend")
        return f"Non connecte{f' [{backend}]' if backend else ''}"
    if "paired_count" in data or "connected_devices" in data:
        connected = data.get("connected_devices") or []
        powered = data.get("powered")
        if connected:
            names = ", ".join(
                d.get("name", str(d)) if isinstance(d, dict) else str(d)
                for d in connected[:3]
            )
            return f"Bluetooth connecte: {names}"
        paired = data.get("paired_count", 0)
        backend = data.get("backend", "")
        suffix = f" [{backend}]" if backend else ""
        power = "" if powered is None else (" allume" if powered else " eteint")
        return f"Bluetooth{power}: {paired} appareil(s) appaire(s){suffix}"
    device = data.get("device")
    if isinstance(device, dict):
        name = device.get("name") or device.get("addr") or "appareil"
        flags: list[str] = []
        if device.get("paired"):
            flags.append("appaire")
        if device.get("connected") or data.get("connected"):
            flags.append("connecte")
        if data.get("synced"):
            flags.append("synchronise")
        flag_s = ", ".join(flags) if flags else "ok"
        return f"Bluetooth {name}: {flag_s}"
    if "disconnected" in data and isinstance(data.get("disconnected"), list):
        n = data.get("count", len(data["disconnected"]))
        return f"Bluetooth deconnecte ({n})"
    if "sent_to" in data:
        return f"Envoye a {data['sent_to']}"
    if "draft_id" in data:
        return f"Brouillon {data['draft_id']} pret"
    if "nodes" in data and "online" in data:
        return f"Cluster: {data['online']}/{data['nodes']} noeuds en ligne"
    if isinstance(nested, list):
        if nested and isinstance(nested[0], dict):
            sample = nested[0]
            if "stars" in sample or (sample.get("url") and "github" in str(sample.get("url", ""))):
                return f"{len(nested)} depot(s) GitHub"
            if "texte" in sample or "heure" in sample:
                done = sum(1 for x in nested if isinstance(x, dict) and x.get("fait"))
                return f"{len(nested)} entree(s) agenda ({done} faite(s))"
            if "entity_id" in sample or "state" in sample:
                return f"{len(nested)} appareil(s) domotique"
            if "index" in sample and "name" in sample:
                return f"{len(nested)} peripherique(s)"
        return f"{len(nested)} element(s)"
    if nested is None:
        return "OK"
    if isinstance(nested, (int, float)):
        return f"Resultat: {nested}"
    if isinstance(nested, str):
        return nested[:200]
    if "etat" in data or ("score" in data and "systems" in data):
        return f"Sante: {data.get('etat', '?')} (score {data.get('score', '?')})"
    if "platform" in data and "cpu" in data:
        plat = data.get("platform") or {}
        cpu = data.get("cpu") or {}
        return f"Diagnostic {plat.get('system', '?')} — {cpu.get('logical_cores', '?')} coeurs"
    if "total" in data and ("sans_heure" in data or "dus_maintenant" in data):
        return f"Agenda: {data.get('total', 0)} entree(s)"
    if "configured" in data and "devices" in data:
        return f"Domotique: {len(data.get('devices') or [])} appareil(s)"
    if "mics" in data or "speakers" in data:
        n = len(data.get("mics") or []) + len(data.get("speakers") or [])
        return f"{n} peripherique(s) audio"
    if data.get("stl") or data.get("path") or data.get("file"):
        return f"Fichier pret: {data.get('stl') or data.get('path') or data.get('file')}"
    if "text" in data and isinstance(data.get("text"), str) and data["text"].strip():
        return data["text"].strip().splitlines()[0][:200]
    if data.get("networks") is not None:
        return f"{data.get('count', len(data.get('networks') or []))} reseau(x) Wi-Fi"
    if data.get("devices") is not None and "paired_count" not in data and "configured" not in data:
        return f"{data.get('count', len(data.get('devices') or []))} appareil(s) Bluetooth"
    if isinstance(nested, (int, float)) is False and nested == []:
        return "Aucun resultat"
    if nested == []:
        return "Aucun resultat"
    if data:
        # Prefer a few readable keys
        for key in ("message", "note", "status", "state", "summary"):
            if data.get(key) not in (None, ""):
                return str(data[key])[:200]
        return ", ".join(f"{k}={v}" for k, v in list(data.items())[:4])
    return "OK"


def format_user_detail(res: Any) -> str:
    """Multi-line human detail for app output panes (never raw JSON by default)."""
    if not isinstance(res, dict):
        return str(res)
    lines = [format_user_result(res), ""]
    if not res.get("ok"):
        for key in ("error", "code", "warning", "action", "resource_id", "ssid", "addr"):
            if res.get(key) not in (None, ""):
                lines.append(f"{key}: {res[key]}")
        return "\n".join(lines).strip()
    if res.get("preview") and not isinstance(res.get("result"), (dict, list)):
        lines.append(str(res.get("preview")))
        if res.get("draft_id"):
            lines.insert(1, f"draft_id: {res.get('draft_id')}")
        return "\n".join(x for x in lines if x is not None).strip()
    payload: Any
    if "result" in res:
        payload = res.get("result")
    else:
        payload = {k: v for k, v in res.items() if k not in ("ok",)}
    body = _humanize_value(payload)
    if body and body.strip() and body.strip() != "(vide)":
        lines.append(body)
    if res.get("warning"):
        lines.append(f"\nAvertissement: {res['warning']}")
    return "\n".join(lines).strip()


def json_dumps(data: Any) -> str:
    import json

    return json.dumps(data, indent=2, ensure_ascii=False, default=str)


def selected_text(list_widget) -> str:
    item = list_widget.currentItem()
    return item.text() if item else ""

