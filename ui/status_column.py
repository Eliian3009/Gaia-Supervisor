"""Colonne droite — état système vivant, cartes interactives, aperçu module.

Poll tiered (threads + signaux Qt thread-safe) :
  - ressources : 5 s
  - nœuds : 8 s
  - réseau + périphériques : 15 s
  - USB : 30 s
  - courriel : 45 s
"""
from __future__ import annotations

import os
import subprocess
import threading
from typing import Any, Callable, Optional

from PyQt6.QtCore import Qt, QTimer, QMetaObject, Q_ARG, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QTextEdit, QVBoxLayout, QWidget,
)

import gaia_common as gc
from core.gaia_common import GAIA_VERSION
from ui.card_styles import sync_from_theme, shell_qss, chip_badge_style, status_dot_style
from ui.color_constants import C_ACCENT, C_ERR, C_INK, C_LINE, C_MUTED, C_OK, C_PANEL, C_PANEL2, C_WARN
from ui.metric_row import MetricRow
from ui.dpi import fluid_bounds
from ui.status_card_widget import StatusCard
from ui.status_column_handlers import StatusColumnHandlers
from ui.status_column_polls import StatusColumnPolls
from ui.status_collectors import (
    collect_resources, format_nodes, format_devices, format_network,
    format_usb, format_mail, fetch_monitoring, socket_ok,
)

try:
    from core.monitoring import MONITOR_HOST, MONITOR_PORT
except Exception:
    from os import environ
    MONITOR_HOST = environ.get("GAIA_MONITOR_HOST", "127.0.0.1")
    MONITOR_PORT = int(environ.get("GAIA_MONITOR_PORT", "5500"))


def _safe_call(fn: Callable[..., Any], default: Any = None) -> Any:
    try:
        return fn()
    except Exception:
        return default


class StatusColumn(QFrame):
    """Colonne droite — état machine, nœuds, réseau, aperçu module."""

    WIDTH = 300
    module_requested = pyqtSignal(str)

    def __init__(self, ping_fn: Optional[Callable[[str, float], bool]] = None, parent=None):
        super().__init__(parent)
        self.setObjectName("status_column")
        min_w, max_w = fluid_bounds(self.WIDTH)
        self.setMinimumWidth(min_w)
        self.setMaximumWidth(max_w)
        self._ping = ping_fn or self._default_ping
        self._stopped = False
        self._handlers = StatusColumnHandlers(self)
        self._polls = StatusColumnPolls(self._ping, MONITOR_HOST, MONITOR_PORT)

        self._build_ui()
        if os.environ.get("GAIA_TEST_MODE") == "1":
            # Tests : pas de poll USB/réseau/mail en tâche de fond (bloque processEvents).
            pass
        else:
            self._start_timers()
            QTimer.singleShot(150, self.refresh_all)

    def _gui_apply(self, method: str, value: Any) -> None:
        try:
            import sip
            if sip.isdeleted(self):
                return
            QMetaObject.invokeMethod(
                self, method, Qt.ConnectionType.QueuedConnection, Q_ARG(type(value), value)
            )
        except Exception:
            pass

    def _default_ping(self, ip: str, timeout: float = 0.5) -> bool:
        if os.environ.get("GAIA_SIM"):
            return False
        try:
            from kernel.node import portable_ping
            return portable_ping(ip, timeout=timeout)
        except Exception:
            import platform
            system = platform.system().lower()
            try:
                if system == "windows":
                    cmd = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), ip]
                else:
                    cmd = ["ping", "-c", "1", "-W", str(max(1, int(timeout))), ip]
                r = subprocess.run(
                    cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=timeout + 1
                )
                return r.returncode == 0
            except Exception:
                return False

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.setSpacing(8)

        head = QHBoxLayout()
        brand = QLabel("ÉTAT LIVE")
        brand.setObjectName("section_title")
        head.addWidget(brand)
        head.addStretch()
        self._auto_chip = QLabel("Autopilot · …")
        self._auto_chip.setObjectName("chip_badge")
        self._auto_chip.setStyleSheet(chip_badge_style())
        head.addWidget(self._auto_chip)
        refresh = QPushButton("↻")
        refresh.setObjectName("refresh_btn")
        refresh.setFixedSize(28, 28)
        refresh.setToolTip("Rafraîchir tout")
        refresh.clicked.connect(self.refresh_all)
        head.addWidget(refresh)
        outer.addLayout(head)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        body = QWidget()
        self._cards_layout = QVBoxLayout(body)
        self._cards_layout.setContentsMargins(0, 0, 0, 0)
        self._cards_layout.setSpacing(8)

        self._card_res = StatusCard("💻", "Ressources", "health", show_summary=False)
        self._card_res.open_requested.connect(lambda: self.module_requested.emit("health"))
        res_lay = self._card_res.body_layout()
        self._cpu_row = MetricRow("⚡", "CPU")
        self._ram_row = MetricRow("🧠", "RAM")
        self._gpu_row = MetricRow("🎮", "GPU")
        res_lay.addWidget(self._cpu_row)
        res_lay.addWidget(self._ram_row)
        res_lay.addWidget(self._gpu_row)
        self._disk_lbl = QLabel("💾 Disque : …")
        self._disk_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        res_lay.addWidget(self._disk_lbl)

        self._card_mon = StatusCard("📊", "Monitoring Live", show_summary=False)
        mon_lay = self._card_mon.body_layout()
        self._mon_status_lbl = QLabel("État : …")
        self._mon_status_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        mon_lay.addWidget(self._mon_status_lbl)
        self._mon_mesh_lbl = QLabel("Mesh : …")
        self._mon_mesh_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        mon_lay.addWidget(self._mon_mesh_lbl)
        self._cards_layout.addWidget(self._card_mon)

        self._card_nodes = StatusCard("🖧", "Cluster RJ45", "health")
        self._card_nodes.open_requested.connect(lambda: self.module_requested.emit("health"))
        self._cards_layout.addWidget(self._card_nodes)

        self._card_net = StatusCard("📶", "Réseau", "network")
        self._card_net.open_requested.connect(lambda: self.module_requested.emit("network"))
        self._cards_layout.addWidget(self._card_net)

        self._card_dev = StatusCard("🎤", "Périphériques", "vision")
        self._card_dev.open_requested.connect(lambda: self.module_requested.emit("vision"))
        self._cards_layout.addWidget(self._card_dev)

        self._card_usb = StatusCard("🔌", "USB", "terminal")
        self._card_usb.open_requested.connect(lambda: self.module_requested.emit("terminal"))
        self._cards_layout.addWidget(self._card_usb)

        self._card_mail = StatusCard("✉", "Courriel", "mail")
        self._card_mail.open_requested.connect(lambda: self.module_requested.emit("mail"))
        self._cards_layout.addWidget(self._card_mail)

        self._cards_layout.addStretch()
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

        preview_head = QHBoxLayout()
        self._preview_title = QLabel("🔍 Aperçu module")
        self._preview_title.setStyleSheet(f"color:{C_ACCENT}; font-size:11px; font-weight:600;")
        preview_head.addWidget(self._preview_title)
        preview_head.addStretch()
        clear_btn = QPushButton("Effacer")
        clear_btn.setObjectName("card_action")
        clear_btn.setToolTip("Effacer l'aperçu du module")
        clear_btn.clicked.connect(self._clear_preview)
        preview_head.addWidget(clear_btn)
        outer.addLayout(preview_head)

        self._preview = QTextEdit()
        self._preview.setObjectName("preview_box")
        self._preview.setReadOnly(True)
        self._preview.setMaximumHeight(110)
        self._preview.setPlaceholderText("Sélectionnez un élément dans un module…")
        self._preview.setText("Prêt — cliquez un élément ou lancez une action.")
        outer.addWidget(self._preview)

        self._last_refresh = QLabel(f"Gaia-Opal v{GAIA_VERSION} · Mise à jour : …")
        self._last_refresh.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
        self._last_refresh.setAlignment(Qt.AlignmentFlag.AlignRight)
        outer.addWidget(self._last_refresh)

    def apply_theme(self, panel: str, line: str) -> None:
        sync_from_theme()
        self.setStyleSheet(shell_qss(panel, line, border_side="left"))

    def _clear_preview(self) -> None:
        self._preview.clear()
        self._preview.setPlaceholderText("Sélectionnez un élément dans un module…")
        self._preview_title.setText("🔍 Aperçu module")

    def _start_timers(self) -> None:
        self._t_res = QTimer(self)
        self._t_res.timeout.connect(self._poll_resources)
        self._t_res.start(5000)

        self._t_ping = QTimer(self)
        self._t_ping.timeout.connect(self._poll_nodes)
        self._t_ping.start(8000)

        self._t_dev = QTimer(self)
        self._t_dev.timeout.connect(self._poll_devices_network)
        self._t_dev.start(15000)

        self._t_usb = QTimer(self)
        self._t_usb.timeout.connect(self._poll_usb)
        self._t_usb.start(30000)

        self._t_mail = QTimer(self)
        self._t_mail.timeout.connect(self._poll_mail)
        self._t_mail.start(45000)

        self._t_auto = QTimer(self)
        self._t_auto.timeout.connect(self._poll_autopilot)
        self._t_auto.start(3000)
        self._poll_autopilot()

        self._t_mon = QTimer(self)
        self._t_mon.timeout.connect(self._poll_monitoring)
        self._t_mon.start(10000)
        self._poll_monitoring()

    def stop_timers(self) -> None:
        self._stopped = True
        for name in ("_t_ping", "_t_res", "_t_dev", "_t_usb", "_t_mail", "_t_auto", "_t_mon"):
            t = getattr(self, name, None)
            if t is not None:
                t.stop()

    def show_preview(self, text: str, kind: str = "text") -> None:
        header = "🔍 Aperçu module"
        if kind and kind != "text":
            header = f"🔍 Aperçu · {kind}"
        self._preview_title.setText(header)
        self._preview.setPlainText(str(text).strip())

    def show_content(self, text: str, kind: str = "text") -> None:
        self.show_preview(text, kind)

    def refresh_all(self) -> None:
        self._poll_resources()
        self._poll_nodes()
        self._poll_devices_network()
        self._poll_usb()
        self._poll_mail()
        self._poll_autopilot()
        from datetime import datetime
        self._last_refresh.setText(f"Mise à jour : {datetime.now().strftime('%H:%M:%S')}")

    def _run_bg(self, work: Callable[[], None]) -> None:
        if self._stopped:
            return
        def guarded() -> None:
            if self._stopped:
                return
            try:
                work()
            except Exception:
                pass
        threading.Thread(target=guarded, daemon=True).start()

    def _poll_autopilot(self) -> None:
        self._run_bg(lambda: self._polls.poll_autopilot(self._gui_apply))

    def _poll_resources(self) -> None:
        self._run_bg(lambda: self._polls.poll_resources(self._gui_apply))

    def _collect_resources(self) -> dict:
        """Alias synchrone (tests + collecte directe) — même forme que status_collectors."""
        return collect_resources()

    def _poll_nodes(self) -> None:
        self._run_bg(lambda: self._polls.poll_nodes(self._gui_apply))

    def _poll_devices_network(self) -> None:
        self._run_bg(lambda: self._polls.poll_devices_network(self._gui_apply))

    def _poll_usb(self) -> None:
        self._run_bg(lambda: self._polls.poll_usb(self._gui_apply))

    def _poll_mail(self) -> None:
        self._run_bg(lambda: self._polls.poll_mail(self._gui_apply))

    def _poll_monitoring(self) -> None:
        self._run_bg(lambda: self._polls.poll_monitoring(self._gui_apply))

    # --- Handlers délégués ---
    def apply_autopilot(self, on: bool) -> None:
        self._handlers.apply_autopilot(on)

    def apply_monitoring(self, health: dict) -> None:
        self._handlers.apply_monitoring(health)

    def apply_resources(self, data: dict) -> None:
        self._handlers.apply_resources(data)

    def apply_nodes(self, text: str) -> None:
        self._handlers.apply_nodes(text)

    def apply_network(self, text: str) -> None:
        self._handlers.apply_network(text)

    def apply_devices(self, text: str) -> None:
        self._handlers.apply_devices(text)

    def apply_usb(self, text: str) -> None:
        self._handlers.apply_usb(text)

    def apply_mail(self, text: str) -> None:
        self._handlers.apply_mail(text)
