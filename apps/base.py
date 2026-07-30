"""apps/base.py — BaseAppPanel : socle commun des apps Gaia-Opal.

Norme CONVENTIONS.md : bootstrap, ok()/err(), cfg(), Trust=0.
Appels outils via ToolRegistry (modules directs si registry indisponible).
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path
from typing import Any, Optional

import bootstrap  # noqa: F401 — injecte core/ modules/ kernel/

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def _ensure_kernel_package() -> None:
    """Garantit que `kernel` se résout comme package (pas kernel/kernel.py).

    bootstrap place `kernel/` en tête de sys.path ; on remet la racine repo
    en premier sans modifier bootstrap lui-même.
    """
    root = str(ROOT)
    while root in sys.path:
        sys.path.remove(root)
    sys.path.insert(0, root)


def _ok(**data) -> dict:
    try:
        from gaia_common import ok
        return ok(**data)
    except Exception:
        return {"ok": True, **data}


def _err(msg: str) -> dict:
    try:
        from gaia_common import err
        return err(msg)
    except Exception:
        return {"ok": False, "error": str(msg)}


class BaseAppPanel(QWidget):
    """Panneau d'application Gaia-Opal.

    Sous-classes : surcharger `refresh()` et brancher les widgets métiers.
    """

    APP_ID = "base"
    APP_TITLE = "App"
    APP_DESCRIPTION = ""
    APP_ICON = "📦"

    def __init__(self, title: str = None, description: str = None,
                 icon: str = None, parent=None):
        super().__init__(parent)
        self._title = title or self.APP_TITLE
        self._description = description or self.APP_DESCRIPTION
        self._icon = icon or self.APP_ICON
        self._registry = None
        self._last_error: Optional[str] = None

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        header = QHBoxLayout()
        self._title_lbl = QLabel(f"{self._icon}  {self._title}")
        self._title_lbl.setObjectName("title")
        header.addWidget(self._title_lbl)
        header.addStretch()
        self._btn_refresh = QPushButton("↻ Refresh")
        self._btn_refresh.clicked.connect(self.refresh)
        header.addWidget(self._btn_refresh)
        root.addLayout(header)

        self._desc_lbl = QLabel(self._description)
        self._desc_lbl.setObjectName("muted")
        self._desc_lbl.setWordWrap(True)
        root.addWidget(self._desc_lbl)

        self._status_lbl = QLabel("")
        self._status_lbl.setObjectName("status")
        self._status_lbl.setWordWrap(True)
        root.addWidget(self._status_lbl)

        self.body = QFrame()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 4, 0, 0)
        self.body_layout.setSpacing(6)
        root.addWidget(self.body, 1)

        self.build_ui()

    # ── API sous-classes ─────────────────────────────────────────

    def build_ui(self):
        """Construire les widgets dans `self.body_layout`."""
        pass

    def refresh(self):
        """Recharger les données de l'app. À surcharger."""
        self.set_status("Prêt")

    def set_status(self, text: str, error: bool = False):
        prefix = "⚠ " if error else "· "
        self._status_lbl.setText(prefix + (text or ""))
        self._last_error = text if error else None

    def show_result(self, result: Any, ok_msg: str = "OK"):
        """Affiche un résumé ok/err dans la barre de statut."""
        if isinstance(result, dict):
            if result.get("ok") is False or ("error" in result and result.get("ok") is not True):
                err_txt = str(result.get("error") or result)[:200]
                self.set_status(err_txt, error=True)
                return False
            self.set_status(ok_msg)
            return True
        self.set_status(ok_msg)
        return True

    @staticmethod
    def fmt_json(data: Any, limit: int = 4000) -> str:
        try:
            txt = json.dumps(data, ensure_ascii=False, indent=2, default=str)
        except Exception:
            txt = str(data)
        if len(txt) > limit:
            return txt[:limit] + "\n…"
        return txt

    # ── ToolRegistry ─────────────────────────────────────────────

    def _get_registry(self):
        if self._registry is not None:
            return self._registry
        try:
            _ensure_kernel_package()
            from kernel.tool import get_tool_registry
            self._registry = get_tool_registry()
        except Exception as e:
            self._registry = None
            self.set_status(f"ToolRegistry indisponible: {e}", error=True)
        return self._registry

    def call_tool(self, name: str, **kwargs) -> dict:
        """Appelle un outil via ToolRegistry. Retour toujours {ok:...}.

        Fallback : import direct du module si le registre échoue
        (supervisor down, collision de noms, etc.).
        """
        reg = self._get_registry()
        if reg is not None:
            try:
                result = reg.call(name, **kwargs)
                if isinstance(result, dict) and "ok" in result:
                    return result
                return _ok(result=result)
            except Exception as e:
                # tente fallback module
                fb = self._call_module_fallback(name, **kwargs)
                if fb is not None:
                    return fb
                return _err(str(e))
        fb = self._call_module_fallback(name, **kwargs)
        if fb is not None:
            return fb
        return _err(f"outil '{name}' inaccessible (registry down)")

    def _call_module_fallback(self, name: str, **kwargs) -> Optional[dict]:
        """Map outil → module pour appels directs hors registre."""
        mapping = {
            "agenda_list": ("daily_agent", "agenda_list"),
            "agenda_add": ("daily_agent", "agenda_add"),
            "agenda_del": ("daily_agent", "agenda_del"),
            "agenda_toggle": ("daily_agent", "agenda_toggle"),
            "agenda_due_now": ("daily_agent", "agenda_due_now"),
            "overview": ("smart_agenda", "overview"),
            "diagnose": ("hardware_diag", "diagnose"),
            "get_status": ("presence", "get_status"),
            "generate": ("gaia_3d", "generate"),
            "dream_last": ("gaia_dreams", "dream_last"),
            "dream_all": ("gaia_dreams", "dream_all"),
            "dream_cycle": ("gaia_dreams", "dream_cycle"),
            "illustrate": ("gaia_dreams_image", "illustrate"),
            "query": ("rag_docs", "query"),
            "index_docs": ("rag_docs", "index_docs"),
            "list_snapshots": ("archive_manager", "list_snapshots"),
            "test_connection": ("email_client", "test_connection"),
            "draft": ("email_client", "draft"),
            "confirm_send": ("email_client", "confirm_send"),
            "list_devices": ("domotic", "list_devices"),
            "toggle": ("domotic", "toggle"),
            "search_repos": ("github_search", "search_repos"),
            "repo_info": ("github_search", "repo_info"),
            "list_audio_devices": ("devices", "list_audio_devices"),
            "speak": ("voice_engine", "speak"),
            "list_cameras": ("devices", "list_cameras"),
            "recommended_threshold": ("face_config", "recommended_threshold"),
            "wifi_scan": ("network_devices", "wifi_scan"),
            "wifi_status": ("network_devices", "wifi_status"),
            "wifi_connect": ("network_devices", "wifi_connect"),
            "wifi_disconnect": ("network_devices", "wifi_disconnect"),
            "wifi_networks": ("network_devices", "wifi_networks"),
            "bt_scan": ("bluetooth_devices", "bt_scan"),
            "bt_status": ("bluetooth_devices", "bt_status"),
            "bt_pair": ("bluetooth_devices", "bt_pair"),
            "bt_unpair": ("bluetooth_devices", "bt_unpair"),
            "bt_connect": ("bluetooth_devices", "bt_connect"),
            "bt_disconnect": ("bluetooth_devices", "bt_disconnect"),
            "bt_sync": ("bluetooth_devices", "bt_sync"),
            "bt_devices": ("bluetooth_devices", "bt_devices"),
        }
        entry = mapping.get(name)
        if not entry:
            return None
        mod_name, fn_name = entry
        try:
            mod = importlib.import_module(mod_name)
            fn = getattr(mod, fn_name)
            result = fn(**kwargs)
            if isinstance(result, dict) and "ok" in result:
                return result
            return _ok(result=result)
        except Exception as e:
            return _err(f"{mod_name}.{fn_name}: {e}")
