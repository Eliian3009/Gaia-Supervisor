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
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import gaia_common as gc
from core.gaia_common import GAIA_VERSION

from ui.card_styles import (
    sync_from_theme,
    shell_qss,
    chip_badge_style,
    status_dot_style,
)
from ui.color_constants import (
    C_ACCENT, C_ACCENT_DIM, C_ERR, C_INK, C_LINE, C_MUTED,
    C_OK, C_PANEL, C_PANEL2, C_WARN,
)
from ui.metric_row import MetricRow
from ui.dpi import fluid_bounds
from ui.status_collectors import (
    collect_resources,
    format_nodes,
    format_devices,
    format_network,
    format_usb,
    format_mail,
    fetch_monitoring,
    socket_ok,
)

# V900.2 — import config monitoring centralisé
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


class StatusCard(QFrame):
    """Carte repliable avec en-tête, indicateur et action."""

    open_requested = pyqtSignal()

    def __init__(
        self,
        icon: str,
        title: str,
        module_id: str = "",
        *,
        show_summary: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("status_card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._module_id = module_id
        self._expanded = True

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(6)

        self._head = QWidget()
        head = QHBoxLayout(self._head)
        head.setContentsMargins(0, 0, 0, 0)
        head.setSpacing(6)
        self._dot = QLabel("●")
        self._dot.setFixedWidth(12)
        self._dot.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.set_status("idle")
        self._title = QLabel(f"{icon}  {title}")
        self._title.setObjectName("card_title")
        self._title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        head.addWidget(self._dot)
        head.addWidget(self._title, 1)
        self._chevron = QPushButton("▾")
        self._chevron.setFixedSize(22, 22)
        self._chevron.setToolTip("Replier ou déplier cette carte")
        self._chevron.setFlat(True)
        self._chevron.setCursor(Qt.CursorShape.PointingHandCursor)
        self._chevron.setStyleSheet(f"color:{C_MUTED}; font-size:10px; border:none;")
        self._chevron.clicked.connect(self._toggle)
        head.addWidget(self._chevron)
        if module_id:
            open_btn = QPushButton("Ouvrir →")
            open_btn.setObjectName("card_action")
            open_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            open_btn.setToolTip(f"Ouvrir le module {title}")
            open_btn.clicked.connect(self.open_requested.emit)
            head.addWidget(open_btn)
        self._head.mousePressEvent = self._on_head_click  # type: ignore[method-assign]
        root.addWidget(self._head)

        self._body_host = QWidget()
        self._body_layout = QVBoxLayout(self._body_host)
        self._body_layout.setContentsMargins(0, 0, 0, 0)
        self._body_layout.setSpacing(4)
        root.addWidget(self._body_host)

        self._summary: Optional[QLabel] = None
        if show_summary:
            self._summary = QLabel("…")
            self._summary.setObjectName("card_body")
            self._summary.setWordWrap(True)
            self._body_layout.addWidget(self._summary)

    def body_layout(self) -> QVBoxLayout:
        return self._body_layout

    def set_status(self, level: str) -> None:
        """ok | warn | err | idle"""
        colors = {"ok": C_OK, "warn": C_WARN, "err": C_ERR, "idle": C_MUTED}
        self._dot.setStyleSheet(f"color:{colors.get(level, C_WARN)}; font-size:10px;")

    def set_summary(self, text: str) -> None:
        if self._summary is not None:
            self._summary.setText(text)

    def _toggle(self) -> None:
        self._expanded = not self._expanded
        self._body_host.setVisible(self._expanded)
        self._chevron.setText("▾" if self._expanded else "▸")

    def _on_head_click(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle()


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

        self._build_ui()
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
        def work():
            on = False
            try:
                from core import autopilot as ap
                on = bool(ap.is_enabled())
            except Exception:
                pass
            self._gui_apply("_apply_autopilot", on)
        self._run_bg(work)

    def _poll_resources(self) -> None:
        def work():
            self._gui_apply("_apply_resources", collect_resources())
        self._run_bg(work)

    def _poll_nodes(self) -> None:
        def work():
            self._gui_apply("_apply_nodes", format_nodes(self._ping, socket_ok))
        self._run_bg(work)

    def _poll_devices_network(self) -> None:
        def work():
            self._gui_apply("_apply_devices", format_devices())
            self._gui_apply("_apply_network", format_network())
        self._run_bg(work)

    def _poll_usb(self) -> None:
        def work():
            self._gui_apply("_apply_usb", format_usb())
        self._run_bg(work)

    def _poll_mail(self) -> None:
        def work():
            self._gui_apply("_apply_mail", format_mail())
        self._run_bg(work)

    def _poll_monitoring(self) -> None:
        def work():
            health = fetch_monitoring(MONITOR_HOST, MONITOR_PORT)
            self._gui_apply("_apply_monitoring", health)
        self._run_bg(work)

    def _apply_autopilot(self, on: bool) -> None:
        if on:
            self._auto_chip.setText("Autopilot · ON")
            self._auto_chip.setStyleSheet(chip_badge_style(on=True))
        else:
            self._auto_chip.setText("Autopilot · OFF")
            self._auto_chip.setStyleSheet(chip_badge_style())

    def _apply_monitoring(self, health: dict) -> None:
        ok = health.get("ok", False)
        mesh = health.get("mesh_nodes", 0)
        status_text = "OK" if ok else "Down"
        status_color = C_OK if ok else C_ERR
        self._mon_status_lbl.setText(f"État : {status_text}")
        self._mon_status_lbl.setStyleSheet(f"color:{status_color}; font-size:10px; font-weight:600;")
        mesh_color = C_OK if mesh >= 2 else (C_WARN if mesh >= 1 else C_ERR)
        self._mon_mesh_lbl.setText(f"Mesh : {mesh}/2 nodes")
        self._mon_mesh_lbl.setStyleSheet(f"color:{mesh_color}; font-size:10px;")
        self._card_mon.set_status("ok" if ok and mesh >= 1 else "warn")

    def _apply_resources(self, data: dict) -> None:
        self._cpu_row.set_value(data.get("cpu"))
        self._ram_row.set_value(data.get("ram"))
        gpu = data.get("gpu")
        self._gpu_row.set_value(gpu, extra="N/A" if gpu is None else "")
        disk = data.get("disk_text", "—")
        self._disk_lbl.setText(f"💾 {disk}")
        worst = max(
            (x for x in (data.get("cpu"), data.get("ram"), data.get("gpu")) if x is not None),
            default=0,
        )
        if worst >= 85:
            self._card_res.set_status("warn")
        elif data.get("cpu") is not None or data.get("ram") is not None:
            self._card_res.set_status("ok")
        else:
            self._card_res.set_status("idle")

    def _apply_nodes(self, text: str) -> None:
        self._card_nodes.set_summary(text)
        if "en ligne" in text and "hors ligne" not in text.split("\n")[0]:
            self._card_nodes.set_status("ok")
        elif "en ligne" in text:
            self._card_nodes.set_status("warn")
        else:
            self._card_nodes.set_status("err")

    def _apply_network(self, text: str) -> None:
        self._card_net.set_summary(text)
        low = text.lower()
        if "connecté" in low or "connecte" in low:
            self._card_net.set_status("ok")
        elif "non connecté" in low or "sim" in low:
            self._card_net.set_status("warn")
        else:
            self._card_net.set_status("idle")

    def _apply_devices(self, text: str) -> None:
        self._card_dev.set_summary(text)
        if "✓" in text or "détectée" in text.lower():
            self._card_dev.set_status("ok")
        elif "aucune" in text.lower() or "erreur" in text.lower():
            self._card_dev.set_status("warn")
        else:
            self._card_dev.set_status("idle")

    def _apply_usb(self, text: str) -> None:
        self._card_usb.set_summary(text)
        self._card_usb.set_status("ok" if "PnP" in text else "idle")

    def _apply_mail(self, text: str) -> None:
        self._card_mail.set_summary(text)
        if "non connecté" in text.lower() or "non connecte" in text.lower():
            self._card_mail.set_status("idle")
        elif "🔴" in text:
            self._card_mail.set_status("warn")
        else:
            self._card_mail.set_status("ok")
