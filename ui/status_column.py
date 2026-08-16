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
import shutil
import json
import subprocess
import threading
from typing import Any, Callable, Optional
from urllib.request import urlopen

from PyQt6.QtCore import Qt, QTimer, QMetaObject, Q_ARG, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import gaia_common as gc
from core.gaia_common import GAIA_VERSION

from ui.card_styles import (
    CARD_QSS,
    C_ACCENT,
    C_ACCENT_DIM,
    C_ERR,
    C_INK,
    C_LINE,
    C_MUTED,
    C_OK,
    C_PANEL,
    C_PANEL2,
    C_WARN,
    chip_badge_style,
    shell_qss,
    status_dot_style,
    sync_from_theme,
)
from ui.dpi import fluid_bounds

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


def _pct_bar_color(pct: Optional[int]) -> str:
    if pct is None:
        return C_MUTED
    if pct >= 90:
        return C_ERR
    if pct >= 75:
        return C_WARN
    return C_ACCENT


class MetricRow(QWidget):
    """Barre de charge CPU / RAM / GPU."""

    def __init__(self, icon: str, label: str, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self._icon = QLabel(icon)
        self._icon.setFixedWidth(18)
        self._lbl = QLabel(label)
        self._lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px; min-width:52px;")
        self._bar = QProgressBar()
        self._bar.setRange(0, 100)
        self._bar.setValue(0)
        self._bar.setTextVisible(False)
        self._bar.setFixedHeight(6)
        self._pct = QLabel("—")
        self._pct.setFixedWidth(34)
        self._pct.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._pct.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
        lay.addWidget(self._icon)
        lay.addWidget(self._lbl)
        lay.addWidget(self._bar, 1)
        lay.addWidget(self._pct)

    def set_value(self, pct: Optional[int], extra: str = "") -> None:
        if pct is None:
            self._bar.setValue(0)
            self._pct.setText(extra or "—")
            self._pct.setStyleSheet(f"color:{C_MUTED}; font-size:9px;")
            return
        v = max(0, min(100, int(pct)))
        self._bar.setValue(v)
        color = _pct_bar_color(v)
        self._bar.setStyleSheet(
            f"QProgressBar::chunk {{ background: {color}; border-radius: 4px; }}"
        )
        self._pct.setText(f"{v}%")
        self._pct.setStyleSheet(f"color:{color}; font-size:9px; font-weight:600;")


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
        # Volume 38 — largeur fluide : bornes proportionnelles au lieu d'un
        # pixel dur ; le splitter garde la main (stretch factors 4/1/1).
        min_w, max_w = fluid_bounds(self.WIDTH)
        self.setMinimumWidth(min_w)
        self.setMaximumWidth(max_w)
        self._ping = ping_fn or self._default_ping
        self._stopped = False

        self._build_ui()
        self._start_timers()
        QTimer.singleShot(150, self.refresh_all)

    def _gui_apply(self, method: str, value: Any) -> None:
        """Applique un update UI depuis un thread worker (QueuedConnection).

        Ignore silencieusement si le widget a déjà été détruit (deleteLater),
        ce qui arrive quand un poll résiduel se termine après la fermeture.
        """
        try:
            import sip

            if sip.isdeleted(self):
                return
            QMetaObject.invokeMethod(
                self, method, Qt.ConnectionType.QueuedConnection, Q_ARG(type(value), value)
            )
        except Exception:
            # widget détruit entre le check et l'appel, ou C++ object gone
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

        # En-tête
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

        # ── Ressources (V900.1 monitoring.py intégré) ──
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

        # V900.2 — Carte monitoring HTTP en temps réel (10s poll)
        self._card_mon = StatusCard("📊", "Monitoring Live", show_summary=False)
        mon_lay = self._card_mon.body_layout()
        self._mon_status_lbl = QLabel("État : …")
        self._mon_status_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        mon_lay.addWidget(self._mon_status_lbl)
        self._mon_mesh_lbl = QLabel("Mesh : …")
        self._mon_mesh_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
        mon_lay.addWidget(self._mon_mesh_lbl)
        self._cards_layout.addWidget(self._card_mon)

        # ── Cluster ──
        self._card_nodes = StatusCard("🖧", "Cluster RJ45", "health")
        self._card_nodes.open_requested.connect(lambda: self.module_requested.emit("health"))
        self._cards_layout.addWidget(self._card_nodes)

        # ── Réseau ──
        self._card_net = StatusCard("📶", "Réseau", "network")
        self._card_net.open_requested.connect(lambda: self.module_requested.emit("network"))
        self._cards_layout.addWidget(self._card_net)

        # ── Périphériques ──
        self._card_dev = StatusCard("🎤", "Périphériques", "vision")
        self._card_dev.open_requested.connect(lambda: self.module_requested.emit("vision"))
        self._cards_layout.addWidget(self._card_dev)

        # ── USB ──
        self._card_usb = StatusCard("🔌", "USB", "terminal")
        self._card_usb.open_requested.connect(lambda: self.module_requested.emit("terminal"))
        self._cards_layout.addWidget(self._card_usb)

        # ── Courriel ──
        self._card_mail = StatusCard("✉", "Courriel", "mail")
        self._card_mail.open_requested.connect(lambda: self.module_requested.emit("mail"))
        self._cards_layout.addWidget(self._card_mail)

        self._cards_layout.addStretch()
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

        # ── Aperçu module ──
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
        """Fusionne le thème global avec les styles des cartes."""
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

        # V900.2 — poll HTTP monitoring (kernel.monitoring V901)
        self._t_mon = QTimer(self)
        self._t_mon.timeout.connect(self._poll_monitoring)
        self._t_mon.start(10000)  # 10s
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

    # ── Polls ──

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
            self._gui_apply("_apply_resources", self._collect_resources())

        self._run_bg(work)

    def _poll_nodes(self) -> None:
        def work():
            self._gui_apply("_apply_nodes", self._format_nodes())

        self._run_bg(work)

    def _poll_devices_network(self) -> None:
        def work():
            self._gui_apply("_apply_devices", self._format_devices())
            self._gui_apply("_apply_network", self._format_network())

        self._run_bg(work)

    def _poll_usb(self) -> None:
        def work():
            self._gui_apply("_apply_usb", self._format_usb())

        self._run_bg(work)

    def _poll_mail(self) -> None:
        def work():
            self._gui_apply("_apply_mail", self._format_mail())

        self._run_bg(work)

    def _poll_monitoring(self) -> None:
        """V900.2 — poll HTTP /health (kernel.monitoring V901)."""
        def work():
            try:
                import urllib.request
                with urlopen(f"http://{MONITOR_HOST}:{MONITOR_PORT}/health", timeout=3) as resp:
                    health = json.loads(resp.read().decode("utf-8"))
            except Exception:
                health = {"ok": False, "mesh_nodes": 0, "gpu_available": False}
            self._gui_apply("_apply_monitoring", health)

        self._run_bg(work)

    # ── Apply UI ──

    def _apply_autopilot(self, on: bool) -> None:
        if on:
            self._auto_chip.setText("Autopilot · ON")
            self._auto_chip.setStyleSheet(chip_badge_style(on=True))
        else:
            self._auto_chip.setText("Autopilot · OFF")
            self._auto_chip.setStyleSheet(chip_badge_style())

    def _apply_monitoring(self, health: dict) -> None:
        """Mets à jour la carte Monitoring Live depuis /health HTTP."""
        ok = health.get("ok", False)
        mesh = health.get("mesh_nodes", 0)
        gpu = health.get("gpu_available", False)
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

    # ── Collectors ──

    def _collect_resources(self) -> dict:
        cpu_pct = ram_pct = gpu_pct = None
        disk_text = "Disque : —"
        summary_parts: list[str] = []

        diag = _safe_call(lambda: __import__("hardware_diag", fromlist=["diagnose"]).diagnose())
        if isinstance(diag, dict):
            cpu = diag.get("cpu") or {}
            ram = diag.get("ram") or {}
            cpu_pct = cpu.get("percent")
            ram_pct = ram.get("percent")
            plat = diag.get("platform") or {}
            if plat.get("system"):
                summary_parts.append(f"{plat.get('system')} {plat.get('release', '')}".strip())

        if cpu_pct is None:
            cpu_pct = _safe_call(lambda: self._cpu_fallback())

        try:
            root = "C:\\" if __import__("os").name == "nt" else "/"
            usage = shutil.disk_usage(root)
            free_gb = usage.free / (1024**3)
            used_pct = int(100 * usage.used / usage.total) if usage.total else 0
            disk_text = f"Disque : {free_gb:.0f} Go libres ({used_pct}% utilisé)"
        except Exception:
            pass

        try:
            out = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                text=True,
                timeout=2,
            )
            if out.returncode == 0 and out.stdout.strip():
                first = out.stdout.strip().split("\n")[0].strip()
                if first.isdigit():
                    gpu_pct = int(first)
        except Exception:
            gpu_pct = None

        if cpu_pct is not None:
            summary_parts.append(f"CPU {int(cpu_pct)}%")
        if ram_pct is not None:
            summary_parts.append(f"RAM {int(ram_pct)}%")

        return {
            "cpu": int(cpu_pct) if cpu_pct is not None else None,
            "ram": int(ram_pct) if ram_pct is not None else None,
            "gpu": int(gpu_pct) if gpu_pct is not None else None,
            "disk_text": disk_text,
            "summary": " · ".join(summary_parts) if summary_parts else "Métriques locales",
        }

    def _cpu_fallback(self) -> Optional[int]:
        try:
            import os

            load = os.getloadavg()[0]
            cores = os.cpu_count() or 1
            return min(100, int(100 * load / cores))
        except Exception:
            return None

    def _format_nodes(self) -> str:
        pc_ip = str(gc.cfg("node_pc_ip", "10.0.0.1"))
        mini_ip = str(gc.cfg("node_minipc_ip", "10.0.0.2"))
        pc_ok = self._ping(pc_ip, 0.35)
        mini_ok = self._ping(mini_ip, 0.35)
        lines = [
            self._node_line("Puissance", pc_ip, pc_ok),
            self._node_line("Mini-PC (tête)", mini_ip, mini_ok),
        ]
        if mini_ok:
            ollama_host = str(gc.cfg("ollama_host", "127.0.0.1:11434"))
            if ":" in ollama_host:
                host, port_s = ollama_host.rsplit(":", 1)
                try:
                    port = int(port_s)
                    svc = self._socket_ok(host.strip(), port)
                    lines.append(f"  {'●' if svc else '○'} Ollama {host}:{port} — {'en ligne' if svc else 'hors ligne'}")
                except ValueError:
                    pass
        if not pc_ok and not mini_ok:
            lines.append("  ℹ Mode local / SIM — cluster optionnel")
        return "\n".join(lines)

    def _node_line(self, name: str, ip: str, online: bool) -> str:
        mark = "●" if online else "○"
        state = "en ligne" if online else "hors ligne"
        return f"{mark} {name} ({ip}) — {state}"

    def _socket_ok(self, host: str, port: int, timeout: float = 0.4) -> bool:
        import socket

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        except Exception:
            return False
        finally:
            s.close()

    def _format_devices(self) -> str:
        lines: list[str] = []
        try:
            from devices import list_audio_devices, list_cameras

            cams = list_cameras()
            for c in cams[:3]:
                name = (c.get("name") if isinstance(c, dict) else str(c))[:30]
                lines.append(f"📷 {name} ✓")
            if not cams:
                lines.append("📷 Aucune caméra")

            audio = list_audio_devices()
            if isinstance(audio, dict) and not audio.get("error"):
                for m in (audio.get("mics") or [])[:2]:
                    lines.append(f"🎤 {(m.get('name') or 'Micro')[:26]} ✓")
                for s in (audio.get("speakers") or [])[:1]:
                    lines.append(f"🔊 {(s.get('name') or 'Sortie')[:26]} ✓")
            elif isinstance(audio, dict) and audio.get("error"):
                lines.append(f"🎤 {str(audio['error'])[:40]}")
        except Exception as exc:
            lines.append(f"Erreur : {exc}")
        return "\n".join(lines) if lines else "Aucun périphérique détecté"

    def _format_network(self) -> str:
        lines: list[str] = []
        try:
            try:
                from network_devices import wifi_status
            except Exception:
                from modules.network_devices import wifi_status
            st = wifi_status()
            if isinstance(st, dict):
                data = st.get("result") if isinstance(st.get("result"), dict) else st
                if st.get("ok") or data.get("connected") is not None:
                    if data.get("connected") and data.get("ssid"):
                        sig = data.get("signal")
                        sig_txt = f" · {sig}%" if sig is not None else ""
                        backend = data.get("backend", "")
                        lines.append(f"📶 {data['ssid']}{sig_txt} [{backend}]")
                    else:
                        lines.append(f"📶 Non connecté [{data.get('backend', 'local')}]")
                else:
                    lines.append(f"📶 {str(st.get('error', 'indisponible'))[:42]}")
        except Exception as exc:
            lines.append(f"📶 {exc}")

        try:
            try:
                from bluetooth_devices import bt_status
            except Exception:
                from modules.bluetooth_devices import bt_status

            bt = bt_status()
            if isinstance(bt, dict):
                data = bt.get("result") if isinstance(bt.get("result"), dict) else bt
                if bt.get("ok") or data:
                    connected = data.get("connected_devices") or []
                    if connected:
                        names = ", ".join(
                            (d.get("name") if isinstance(d, dict) else str(d)) for d in connected[:2]
                        )
                        lines.append(f"📡 BT : {names[:40]}")
                    else:
                        lines.append(f"📡 BT : {data.get('paired_count', 0)} appairé(s)")
                else:
                    lines.append(f"📡 BT : {str(bt.get('error', '—'))[:36]}")
        except Exception:
            lines.append("📡 BT : module local")

        return "\n".join(lines) if lines else "Réseau local — scannez depuis le module Réseau"

    def _format_usb(self) -> str:
        try:
            from usb_watch import scan

            data = scan()
            if not isinstance(data, dict):
                return "Scan USB indisponible"
            pnp = data.get("count_pnp", 0)
            open_c = data.get("count_open", 0)
            lines = [f"PnP : {pnp} périphérique(s) · Flux : {open_c}"]
            for d in (data.get("cameras_pnp") or [])[:2]:
                lines.append(f"  · {(d.get('name') or 'USB')[:28]}")
            return "\n".join(lines)
        except Exception as exc:
            return f"USB : {str(exc)[:48]}"

    def _format_mail(self) -> str:
        try:
            from oauth_graph import graph_enabled, unread_count
            from oauth_qr import has_token

            if not graph_enabled() or not has_token("microsoft"):
                return "Microsoft Graph : non connecté\nConfigurez l'onglet Courriel → OAuth"
            res = unread_count(folder="INBOX")
            if not res.get("ok"):
                return f"Graph : {str(res.get('error', '—'))[:48]}"
            unread = int(res.get("unread") or 0)
            total = int(res.get("total") or 0)
            try:
                from core.mail_unread_state import should_notify, update_unread

                update_unread(unread)
                if should_notify(unread):
                    try:
                        from gaia_notify import mail_unread_event
                        from oauth_graph import profile

                        prof = profile()
                        mailbox = prof.get("mail") or prof.get("user_principal_name") or ""
                        mail_unread_event(unread, mailbox)
                    except Exception:
                        pass
            except Exception:
                pass
            if unread:
                return f"🔴 {unread} non lu · {total} message(s) en boîte"
            return f"✅ Boîte à jour · {total} message(s)"
        except Exception as exc:
            return f"Courriel : {str(exc)[:48]}"
