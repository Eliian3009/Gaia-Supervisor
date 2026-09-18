"""Base widgets and tool helpers for Gaia-Opal apps.

Applique le thème cuivre/noir avec glassmorphism :
- Police Inter (fallback système)
- Glassmorphism — transparence, bordures douces, border-radius
- Responsive — QSizePolicy, minimumWidth, adaptation écran
- Raccourcis clavier — Ctrl+1..9 apps, Escape reset
"""
from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path
from typing import Any, Callable

import bootstrap  # noqa: F401 - keep flat Gaia imports working
from PyQt6.QtCore import Qt, pyqtSignal, QEvent, QObject
from PyQt6.QtGui import QFont, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ui.card_qss import _rebuild_card_qss as sync_card_qss
from ui.color_constants import C_ACCENT, C_LINE, C_MUTED, C_PANEL2
from ui.card_styles import (
    status_dot_style,
    copper_console_qss,
    glassmorphism_qss,
    responsive_qss,
)
from ui.qss_qt import sanitize_qt_qss

CARD_QSS = ""  # Sera mis à jour via sync_card_qss()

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
    """Garantit que `kernel` se résout comme package (pas kernel/kernel.py)."""
    kernel_dir = str(ROOT / "kernel")
    while kernel_dir in sys.path:
        sys.path.remove(kernel_dir)
    for path in (ROOT, ROOT / "core", ROOT / "modules"):
        sp = str(path)
        if path.is_dir() and sp not in sys.path:
            sys.path.insert(0, sp)
        elif path.is_dir() and sys.path[0] != str(ROOT):
            if sp == str(ROOT):
                sys.path.remove(sp)
                sys.path.insert(0, sp)


_ensure_kernel_package()

try:
    import gaia_common as gc
except Exception:
    gc = None

# ParallelLogger integration
try:
    from scripts.parallel_logger import ParallelLogger, get_logger as _get_plogger
    _plogger: ParallelLogger | None = None

    def _plog() -> ParallelLogger | None:
        global _plogger
        if _plogger is None:
            try:
                _plogger = _get_plogger()
            except Exception:
                return None
        return _plogger
except Exception:
    _plog = lambda: None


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
    # Calendrier (grille + Google Calendar)
    "calendar_list": ("calendar_agent", "calendar_list"),
    "calendar_get": ("calendar_agent", "calendar_get"),
    "calendar_add": ("calendar_agent", "calendar_add"),
    "calendar_update": ("calendar_agent", "calendar_update"),
    "calendar_delete": ("calendar_agent", "calendar_delete"),
    "calendar_month_grid": ("calendar_agent", "calendar_month_grid"),
    "calendar_sync_pull": ("calendar_agent", "calendar_sync_pull"),
    "calendar_sync_push": ("calendar_agent", "calendar_sync_push"),
    "calendar_push_event": ("calendar_agent", "calendar_push_event"),
    # Notes / contacts / sync comptes
    "notes_list": ("notes_agent", "notes_list"),
    "notes_add": ("notes_agent", "notes_add"),
    "notes_update": ("notes_agent", "notes_update"),
    "notes_delete": ("notes_agent", "notes_delete"),
    "contacts_list": ("contacts_agent", "contacts_list"),
    "contacts_add": ("contacts_agent", "contacts_add"),
    "contacts_delete": ("contacts_agent", "contacts_delete"),
    "account_sync_status": ("account_sync", "status"),
    "account_sync_metadata": ("account_sync", "sync_metadata"),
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
    "docs_query": ("rag_docs", "docs_query"),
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
    "flash_firmware": ("cam_ext", "flash_firmware"),
    "recommended_threshold": ("face_config", "recommended_threshold"),
    # Network aliases expected by Gaia-Opal.
    "wifi_scan": ("network_devices", "wifi_networks"),
    "wifi_status": ("network_devices", "wifi_status"),
    "wifi_connect": ("network_devices", "wifi_connect"),
    "wifi_disconnect": ("network_devices", "wifi_disconnect"),
    "wifi_networks": ("network_devices", "wifi_networks"),
    "connected_devices": ("network_devices", "connected_devices"),
    "intrusions": ("network_devices", "intrusions"),
    "scan": ("usb_watch", "scan"),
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
    "hf_tts": ("hf_spaces_tools", "hf_tts"),
    "hf_image_gen": ("hf_spaces_tools", "hf_image_gen"),
    "hf_image_edit": ("hf_spaces_tools", "hf_image_edit"),
    "hf_image_upscale": ("hf_spaces_tools", "hf_image_upscale"),
    "hf_image_edit_fast": ("hf_spaces_tools", "hf_image_edit_fast"),
    "hf_trace_donate": ("hf_spaces_tools", "hf_trace_donate"),
    "gaia_os_stack": ("hf_spaces_tools", "gaia_os_stack"),
    "hf_spaces_status": ("hf_spaces_tools", "status"),
    # Deploy / fleet / codegraph
    "openship_list": ("openship_deploy", "openship_list"),
    "openship_status": ("openship_deploy", "openship_status"),
    "openship_deploy": ("openship_deploy", "openship_deploy"),
    "spawn_fleet": ("orca_orchestrator", "spawn_fleet"),
    "fleet_status": ("orca_orchestrator", "fleet_status"),
    "build_or_update": ("code_review_graph_bridge", "build_or_update"),
    "get_impact_radius": ("code_review_graph_bridge", "get_impact_radius"),
    "get_review_context": ("code_review_graph_bridge", "get_review_context"),
    "get_minimal_context": ("code_review_graph_bridge", "get_minimal_context"),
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
    if short.startswith("calendar_"):
        return ("calendar_agent", short)
    if short.startswith("notes_"):
        return ("notes_agent", short)
    if short.startswith("contacts_"):
        return ("contacts_agent", short)
    if short.startswith("account_sync_"):
        fn = "status" if short.endswith("_status") else "sync_metadata"
        return ("account_sync", fn)
    if short.startswith("dream_"):
        return ("gaia_dreams", short)
    if short.startswith("wifi_"):
        return ("network_devices", "wifi_networks" if short == "wifi_scan" else short)
    if short.startswith("bt_"):
        return ("bluetooth_devices", short)
    return None


def _import_module(module_name: str):
    import os as _os
    for _cand in (".", "modules", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "modules")):
        _mp = _os.path.abspath(_cand) if not _cand.startswith(".") else _os.path.join(_os.getcwd(), _cand)
        if _os.path.isdir(_mp) and _mp not in sys.path:
            sys.path.insert(0, _mp)
    try:
        return importlib.import_module(module_name)
    except Exception:
        if not module_name.startswith("modules."):
            try:
                return importlib.import_module(f"modules.{module_name}")
            except Exception as _e:
                try:
                    from core.defect_log import log_defect
                    log_defect(f"import {module_name}", _e)
                except Exception:
                    pass
                raise
        raise


def _call_module_fallback(tool: str, **kwargs: Any) -> dict[str, Any]:
    target = _resolve_fallback(tool)
    if not target:
        return _err(f"outil '{tool}' inconnu", code="tool_not_found")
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


# ── Police Inter (fallback système) ─────────────────────────────────────────

def _inter_font() -> QFont:
    """Retourne la police Inter si disponible, sinon fallback système."""
    font = QFont("Inter", 12)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    # Vérifier si Inter est disponible
    from PyQt6.QtGui import QFontDatabase
    available = QFontDatabase.families()
    if "Inter" not in available:
        # Fallback : polices système courantes
        for fallback in ["Segoe UI", "SF Pro", "Helvetica Neue", "Arial"]:
            if fallback in available:
                font = QFont(fallback, 12)
                break
        else:
            font = QFont()
            font.setStyleHint(QFont.StyleHint.SansSerif)
            font.setPointSize(12)
    return font


def _mono_font() -> QFont:
    """Police monospace pour le code / sorties techniques."""
    from PyQt6.QtGui import QFontDatabase
    available = QFontDatabase.families()
    for name in ["JetBrains Mono", "Fira Code", "Consolas", "Courier New"]:
        if name in available:
            return QFont(name, 11)
    font = QFont()
    font.setStyleHint(QFont.StyleHint.Monospace)
    font.setPointSize(11)
    return font


# ── Thème Cuivre / Noir — QSS global ────────────────────────────────────────

COPPER_QSS = sanitize_qt_qss(
    copper_console_qss() + glassmorphism_qss() + responsive_qss()
)


class BaseAppPanel(QWidget):
    """Shared Gaia-Opal panel frame with header, status and tool dispatch.

    Applique le thème cuivre/noir avec glassmorphism, police Inter,
    responsive et raccourcis clavier (Ctrl+1..9, Escape).
    """

    APP_ID = "base"
    TITLE = "Application"
    DESCRIPTION = ""
    ICON = "□"

    preview_requested = pyqtSignal(str)
    open_app_requested = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._build_shell()
        self._setup_responsive()
        self._setup_shortcuts()

    def _build_shell(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 8, 12, 12)
        outer.setSpacing(0)
        self.setStyleSheet(COPPER_QSS)

        shell = QFrame()
        shell.setObjectName("module_shell")
        root = QVBoxLayout(shell)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QFrame()
        header.setObjectName("module_header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(18, 14, 18, 12)
        header_layout.setSpacing(12)

        icon_lbl = QLabel(self.ICON)
        icon_lbl.setObjectName("module_icon_large")
        icon_lbl.setFixedWidth(36)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("font-size: 26px; background: transparent;")
        header_layout.addWidget(icon_lbl)

        text_col = QVBoxLayout()
        text_col.setSpacing(4)
        title_row = QHBoxLayout()
        self._status_dot = QLabel("●")
        self._status_dot.setFixedWidth(10)
        self._status_dot.setStyleSheet(status_dot_style("idle"))
        title_row.addWidget(self._status_dot)
        self.title_label = QLabel(self.TITLE)
        self.title_label.setObjectName("module_title")
        title_row.addWidget(self.title_label, 1)
        self.tier_badge = QLabel("")
        self.tier_badge.setObjectName("tier_badge")
        self.tier_badge.setVisible(False)
        title_row.addWidget(self.tier_badge)
        text_col.addLayout(title_row)

        self.description_label = QLabel(self.DESCRIPTION)
        self.description_label.setObjectName("module_subtitle")
        self.description_label.setWordWrap(True)
        text_col.addWidget(self.description_label)

        self.status_label = QLabel("Prêt.")
        self.status_label.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        text_col.addWidget(self.status_label)
        header_layout.addLayout(text_col, 1)

        self.refresh_btn = QPushButton("↻")
        self.refresh_btn.setObjectName("refresh_btn")
        self.refresh_btn.setFixedSize(32, 32)
        self.refresh_btn.setToolTip("Rafraîchir")
        self.refresh_btn.clicked.connect(self.refresh)
        header_layout.addWidget(self.refresh_btn, 0, Qt.AlignmentFlag.AlignTop)

        erg = self._ergonomics()
        if erg:
            self.tier_badge.setText(erg.tier_label)
            self.tier_badge.setVisible(True)
            if erg.simple_summary and not self.DESCRIPTION:
                self.description_label.setText(erg.simple_summary)

        root.addWidget(header)

        body_wrap = QFrame()
        body_wrap.setObjectName("module_body_wrap")
        body_outer = QVBoxLayout(body_wrap)
        body_outer.setContentsMargins(14, 12, 14, 14)
        body_outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 0, 2, 0)
        self.body_layout.setSpacing(12)
        scroll.setWidget(self.body)
        body_outer.addWidget(scroll, 1)
        root.addWidget(body_wrap, 1)

        outer.addWidget(shell, 1)
        # Pas d'installEventFilter(self) : chaque StyleChange du QSS applicatif
        # reentrerait en Python sur tous les panneaux et gèle l'UI / les tests.

    # ── Responsive ───────────────────────────────────────────────────────────

    def _setup_responsive(self) -> None:
        """Configure le responsive — QSizePolicy, minimumWidth."""
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self.setMinimumWidth(400)

        # Adapter les widgets internes
        for child in self.findChildren(QFrame):
            child.setSizePolicy(
                QSizePolicy.Policy.Preferred,
                QSizePolicy.Policy.Preferred,
            )
        for child in self.findChildren(QLabel):
            child.setSizePolicy(
                QSizePolicy.Policy.Preferred,
                QSizePolicy.Policy.Preferred,
            )
        for child in self.findChildren(QPushButton):
            child.setSizePolicy(
                QSizePolicy.Policy.Minimum,
                QSizePolicy.Policy.Fixed,
            )

    # ── Raccourcis clavier ───────────────────────────────────────────────────

    def _setup_shortcuts(self) -> None:
        """Configure les raccourcis clavier globaux."""
        # Ctrl+1..9 → ouvrir application N
        for i in range(1, 10):
            shortcut = QShortcut(
                QKeySequence(f"Ctrl+{i}"),
                self,
            )
            shortcut.activated.connect(lambda idx=i - 1: self._open_app_by_index(idx))

        # Escape / F1 : QShortcut (pas d'eventFilter Python sur StyleChange)
        escape_shortcut = QShortcut(QKeySequence("Escape"), self)
        escape_shortcut.activated.connect(self.reset_panel)
        f1_shortcut = QShortcut(QKeySequence("F1"), self)
        f1_shortcut.activated.connect(self._help_status)

    def _open_app_by_index(self, idx: int) -> None:
        """Ouvre l'application à l'index donné (Ctrl+1..9)."""
        try:
            from apps.registry import list_apps
            apps = [a.app_id for a in list_apps()]
            if idx < len(apps):
                self.open_app_requested.emit(apps[idx])
                self.set_status(f"Ouverture: {apps[idx]} (Ctrl+{idx + 1})", True)
        except Exception:
            pass

    # ── Navigation clavier (accessibilité) ───────────────────────────────────

    def _help_status(self) -> None:
        app_id = getattr(self, "APP_ID", "unknown")
        self.set_status(f"Aide: app {app_id} — voir docs/ pour le guide.", True)

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() != QEvent.Type.KeyPress:
            return False
        return self._handle_key(event)

    def _handle_key(self, event: QEvent) -> bool:
        from PyQt6.QtCore import QEvent
        key = event.key()
        mods = event.modifiers()

        # Ctrl+1..9 → ouvrir application N
        if mods & Qt.KeyboardModifier.ControlModifier and 1 <= key <= 9:
            idx = key - 1
            self._open_app_by_index(idx)
            return True

        # Escape → réinitialiser le panel
        if key == Qt.Key.Key_Escape:
            self.reset_panel()
            return True

        # Backspace → gestion contextuelle (réserve)
        if key == Qt.Key.Key_Backspace:
            self.set_status("Retour arrière — à implémenter selon contexte.", False)
            return True

        # F1 → aide contextuelle
        if key == Qt.Key.Key_F1:
            app_id = getattr(self, "APP_ID", "unknown")
            self.set_status(f"Aide: app {app_id} — voir docs/ pour le guide.", True)
            return True

        return False

    def reset_panel(self) -> None:
        """Réinitialiser le panel à son état neutre (appelé par Escape)."""
        self.set_status("Panel réinitialisé.", True)

    def _ergonomics(self):
        try:
            from core.module_ergonomics import get_ergonomics
            return get_ergonomics(self.APP_ID)
        except Exception:
            return None

    def add_body_card(self, title: str, widget: QWidget, *, expanded: bool = True) -> QFrame:
        """Section repliable dans le corps du module."""
        card = QFrame()
        card.setObjectName("module_card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(6)
        head = QLabel(title)
        head.setObjectName("card_title")
        head.setStyleSheet(f"color:{C_ACCENT}; font-size:11px; font-weight:600;")
        lay.addWidget(head)
        body_host = QWidget()
        body_lay = QVBoxLayout(body_host)
        body_lay.setContentsMargins(0, 0, 0, 0)
        body_lay.addWidget(widget)
        lay.addWidget(body_host)
        if not expanded:
            body_host.setVisible(False)
        self.body_layout.addWidget(card)
        return card

    def add_expert_section(self, widget: QWidget, label: str = "Options avancées") -> QWidget:
        """Masque un bloc expert derrière un toggle (mode simple)."""
        wrap = QWidget()
        wrap.setLayout(QVBoxLayout())
        wrap.layout().setContentsMargins(0, 0, 0, 0)
        wrap.layout().addWidget(widget)
        if simple_ui_enabled():
            wrap.setVisible(False)
            toggle = QPushButton(f"＋ {label}")
            toggle.setFlat(True)
            toggle.setToolTip("Afficher ou masquer les options avancées")
            toggle.setStyleSheet(f"color:{C_ACCENT}; font-size:11px; text-align:left;")
            toggle.clicked.connect(lambda: wrap.setVisible(not wrap.isVisible()))
            self.body_layout.addWidget(toggle)
        self.body_layout.addWidget(wrap)
        return wrap

    def install_simple_result_area(self, placeholder: str = "Le résultat s'affichera ici en français simple.") -> None:
        """Zone résultat lisible + détails techniques repliables."""
        card = QFrame()
        card.setObjectName("module_card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(10, 8, 10, 8)
        card_lay.setSpacing(4)
        res_title = QLabel("📋 Résultat")
        res_title.setObjectName("card_title")
        res_title.setStyleSheet(f"color:{C_ACCENT}; font-size:11px; font-weight:600;")
        card_lay.addWidget(res_title)

        self.friendly_result = QLabel(placeholder)
        self.friendly_result.setObjectName("friendly_result")
        self.friendly_result.setWordWrap(True)
        self.friendly_result.setMinimumHeight(48)
        card_lay.addWidget(self.friendly_result)

        toggle_row = QHBoxLayout()
        self.details_btn = QPushButton("▸ Détails techniques")
        self.details_btn.setCheckable(True)
        self.details_btn.setFlat(True)
        self.details_btn.setStyleSheet(f"color:{C_MUTED}; font-size:10px; text-align:left;")
        self.details_btn.toggled.connect(self._toggle_details)
        toggle_row.addWidget(self.details_btn)
        toggle_row.addStretch()
        card_lay.addLayout(toggle_row)

        self.detail_output = QPlainTextEdit()
        self.detail_output.setReadOnly(True)
        self.detail_output.setVisible(False)
        self.detail_output.setMaximumHeight(140)
        self.detail_output.setStyleSheet("font-family:monospace; font-size:10px;")
        card_lay.addWidget(self.detail_output)
        self.output = self.detail_output  # compat MODULE_CONTRACTS
        self.body_layout.addWidget(card, 1)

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
        # ParallelLogger integration
        _logger = _plog()
        if _logger is not None:
            level = "INFO" if res.get("ok") else "ERROR"
            _logger.log(level, f"present_result: {title} -> {summary}", source=self.APP_ID)
        if summary:
            self.emit_preview(f"{title}\n{summary}")

    def add_action_row(
        self,
        primary: list[tuple[str, Callable[[], None]]],
        advanced: list[tuple[str, Callable[[], None]]] | None = None,
        tooltip_map: dict[str, str] | None = None,
    ) -> None:
        """Barre d'actions : primaires visibles, avancées en second rang."""
        tooltip_map = tooltip_map or {}
        card = QFrame()
        card.setObjectName("module_card")
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(10, 8, 10, 8)
        card_lay.setSpacing(6)
        act_title = QLabel("⚡ Actions")
        act_title.setObjectName("card_title")
        act_title.setStyleSheet(f"color:{C_ACCENT}; font-size:11px; font-weight:600;")
        card_lay.addWidget(act_title)

        row = QHBoxLayout()
        for i, (label, handler) in enumerate(primary):
            btn = QPushButton(label)
            if i == 0:
                btn.setObjectName("primary")
            tip = tooltip_map.get(label)
            if tip:
                btn.setToolTip(tip)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        row.addStretch()
        card_lay.addLayout(row)

        adv = advanced or []
        if adv:
            adv_row = QHBoxLayout()
            adv_lbl = QLabel("Plus d'options")
            adv_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
            adv_row.addWidget(adv_lbl)
            for label, handler in adv:
                btn = QPushButton(label)
                btn.setObjectName("secondary")
                btn.setStyleSheet(
                    f"QPushButton#secondary {{ background:{C_PANEL2}; color:{C_MUTED}; "
                    f"border:1px solid {C_LINE}; border-radius:6px; padding:4px 8px; font-size:11px; }}"
                )
                tip = tooltip_map.get(label)
                if tip:
                    btn.setToolTip(tip)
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
                toggle.setToolTip("Afficher ou masquer les options avancées")
                toggle.setStyleSheet(f"color:{C_ACCENT}; font-size:11px;")
                toggle.clicked.connect(lambda: wrap.setVisible(not wrap.isVisible()))
                card_lay.addWidget(toggle)
            card_lay.addWidget(wrap)
        self.body_layout.addWidget(card)

    def set_status(self, text: str, ok: bool | None = None) -> None:
        prefix = "✓" if ok is True else "✗" if ok is False else "·"
        self.status_label.setText(f"{prefix} {text}")
        if ok is True:
            self._status_dot.setStyleSheet(status_dot_style("ok"))
        elif ok is False:
            self._status_dot.setStyleSheet(status_dot_style("err"))
        else:
            self._status_dot.setStyleSheet(status_dot_style("idle"))
        try:
            from core.action_log import log_action
            log_action(self.APP_ID, "set_status", ok=ok, detail=text)
        except Exception:
            pass
        # ParallelLogger integration
        _logger = _plog()
        if _logger is not None:
            level = "INFO" if ok is True else "ERROR" if ok is False else "DEBUG"
            _logger.log(level, f"set_status: {text}", source=self.APP_ID)

    def refresh(self) -> None:
        self.set_status("Rafraîchi.")

    def call_tool(self, tool: str, /, **kwargs: Any) -> dict[str, Any]:
        _ensure_kernel_package()
        # Trust gate — avant log / registry (évite exécution silencieuse)
        try:
            from core.trust_mode import gate_tool
            tool_name = tool.split(".")[-1]
            blocked = gate_tool(tool_name, kwargs)
            if blocked is not None:
                # Une seule invite UI si needs_confirm et pas déjà confirmé
                already = bool(
                    kwargs.get("user_confirmed")
                    or kwargs.get("confirmed")
                    or kwargs.get("confirm_token")
                    or kwargs.get("_trust_prompted")
                )
                if (
                    blocked.get("needs_confirm")
                    and not already
                    and not kwargs.get("skip_trust_prompt")
                ):
                    try:
                        from ui.trust_controls import confirm_sensitive_tool
                        accepted = confirm_sensitive_tool(
                            self,
                            tool_name,
                            reason=str(blocked.get("error") or ""),
                            zone=str(blocked.get("zone") or ""),
                        )
                    except Exception:
                        accepted = False
                    if accepted:
                        retry = dict(kwargs)
                        retry["user_confirmed"] = True
                        retry["_trust_prompted"] = True
                        try:
                            from core.confirm_tokens import issue_token
                            retry["confirm_token"] = issue_token(
                                tool_name, str(retry.get("resource_id", "") or "")
                            )
                        except Exception:
                            pass
                        return self.call_tool(tool, **retry)
                return blocked
        except Exception:
            pass
        try:
            from core.action_log import log_action
            log_action(self.APP_ID, f"call_tool:{tool}", detail=str(kwargs)[:300])
        except Exception:
            pass
        # ParallelLogger integration
        _logger = _plog()
        if _logger is not None:
            _logger.info(f"call_tool: {tool} kwargs={str(kwargs)[:200]}", source=self.APP_ID)
        try:
            from kernel.tool import get_tool_registry
            registry = get_tool_registry()
            result = _repair_registry_result(registry.call(tool.split(".")[-1], **kwargs))
            if isinstance(result, dict) and result.get("ok"):
                if _logger is not None:
                    _logger.info(f"call_tool: {tool} -> OK", source=self.APP_ID)
                return result
            fallback = _call_module_fallback(tool, **kwargs)
            if fallback.get("ok"):
                if _logger is not None:
                    _logger.info(f"call_tool: {tool} -> OK (fallback)", source=self.APP_ID)
                return fallback
            if _logger is not None:
                _logger.error(f"call_tool: {tool} -> FAIL: {result.get('error', 'unknown')}", source=self.APP_ID)
            return result
        except Exception as exc:
            if _logger is not None:
                _logger.error(f"call_tool: {tool} -> EXCEPTION: {exc}", source=self.APP_ID)
            return _call_module_fallback(tool, **kwargs)

    def emit_preview(self, text: str, kind: str = "text") -> None:
        """Push human-readable text to the main window preview pane."""
        self.preview_requested.emit(str(text))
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


# Compatibilité — anciens imports utilisent le nom GaiaAppShell pour le panneau de base
GaiaAppShell = BaseAppPanel
