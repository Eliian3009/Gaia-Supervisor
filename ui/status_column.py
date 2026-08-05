"""ui/status_column.py — Colonne droite permanente : état système & équipements.

Poll tiered (threads, ne bloque jamais l'UI) :
  - ping nœuds : 8 s
  - CPU/RAM/GPU : 5 s
  - périphériques + réseau : 15 s
  - USB PnP : 30 s
"""
from __future__ import annotations

import subprocess
import threading
from typing import Any, Callable, Optional

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

import gaia_common as gc


def _safe_call(fn: Callable[..., Any], default: Any = None) -> Any:
    try:
        return fn()
    except Exception:
        return default


class StatusColumn(QFrame):
    """Colonne droite fixe — état machine, nœuds, réseau, périphériques."""

    WIDTH = 280

    def __init__(self, ping_fn: Optional[Callable[[str, float], bool]] = None, parent=None):
        super().__init__(parent)
        self.setObjectName("status_column")
        self.setFixedWidth(self.WIDTH)
        self._ping = ping_fn or self._default_ping
        self._cache: dict[str, Any] = {}
        self._build_ui()
        self._start_timers()
        QTimer.singleShot(100, self.refresh_all)

    def _default_ping(self, ip: str, timeout: float = 0.5) -> bool:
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
                r = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", timeout=timeout + 1)
                return r.returncode == 0
            except Exception:
                return False

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 10, 8, 10)
        outer.setSpacing(6)

        title = QLabel("📊 État système")
        title.setObjectName("title")
        outer.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        body = QWidget()
        self._body_layout = QVBoxLayout(body)
        self._body_layout.setContentsMargins(0, 0, 0, 0)
        self._body_layout.setSpacing(10)

        self.lbl_resources = QLabel("Chargement ressources…")
        self.lbl_resources.setObjectName("muted")
        self.lbl_resources.setWordWrap(True)
        self._body_layout.addWidget(self._section("Ressources", self.lbl_resources))

        self.lbl_nodes = QLabel("Chargement nœuds…")
        self.lbl_nodes.setObjectName("muted")
        self.lbl_nodes.setWordWrap(True)
        self._body_layout.addWidget(self._section("Nœuds cluster", self.lbl_nodes))

        self.lbl_network = QLabel("Chargement réseau…")
        self.lbl_network.setObjectName("muted")
        self.lbl_network.setWordWrap(True)
        self._body_layout.addWidget(self._section("Réseau", self.lbl_network))

        self.lbl_devices = QLabel("Chargement périphériques…")
        self.lbl_devices.setObjectName("muted")
        self.lbl_devices.setWordWrap(True)
        self._body_layout.addWidget(self._section("Périphériques", self.lbl_devices))

        self.lbl_usb = QLabel("USB : …")
        self.lbl_usb.setObjectName("muted")
        self.lbl_usb.setWordWrap(True)
        self._body_layout.addWidget(self._section("USB", self.lbl_usb))

        self.lbl_mail = QLabel("Courriel : …")
        self.lbl_mail.setObjectName("muted")
        self.lbl_mail.setWordWrap(True)
        self._body_layout.addWidget(self._section("Courriel", self.lbl_mail))

        self._body_layout.addStretch()

        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

        self.lbl_preview_header = QLabel("Aperçu")
        self.lbl_preview_header.setObjectName("muted")
        outer.addWidget(self.lbl_preview_header)

        self.lbl_preview = QLabel("Sélectionnez un élément dans un module.")
        self.lbl_preview.setObjectName("muted")
        self.lbl_preview.setWordWrap(True)
        self.lbl_preview.setAlignment(Qt.AlignmentFlag.AlignTop)
        outer.addWidget(self.lbl_preview)

        btn = QPushButton("Rafraîchir")
        btn.clicked.connect(self.refresh_all)
        outer.addWidget(btn)

    def _section(self, heading: str, widget: QLabel) -> QWidget:
        wrap = QWidget()
        lay = QVBoxLayout(wrap)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        h = QLabel(heading)
        h.setObjectName("title")
        h.setStyleSheet("font-size:11px;")
        lay.addWidget(h)
        lay.addWidget(widget)
        return wrap

    def _start_timers(self) -> None:
        self._t_ping = QTimer(self)
        self._t_ping.timeout.connect(self._poll_nodes)
        self._t_ping.start(8000)

        self._t_res = QTimer(self)
        self._t_res.timeout.connect(self._poll_resources)
        self._t_res.start(5000)

        self._t_dev = QTimer(self)
        self._t_dev.timeout.connect(self._poll_devices_network)
        self._t_dev.start(15000)

        self._t_usb = QTimer(self)
        self._t_usb.timeout.connect(self._poll_usb)
        self._t_usb.start(30000)

        self._t_mail = QTimer(self)
        self._t_mail.timeout.connect(self._poll_mail)
        self._t_mail.start(45000)

    def stop_timers(self) -> None:
        for name in ("_t_ping", "_t_res", "_t_dev", "_t_usb", "_t_mail"):
            t = getattr(self, name, None)
            if t is not None:
                t.stop()

    def show_preview(self, text: str, kind: str = "text") -> None:
        header = "Aperçu"
        if kind and kind != "text":
            header = f"Aperçu · {kind}"
        self.lbl_preview_header.setText(header)
        self.lbl_preview.setText(str(text))

    def show_content(self, text: str, kind: str = "text") -> None:
        """Alias compat panels / gaia_opal.set_preview."""
        self.show_preview(text, kind)

    def refresh_all(self) -> None:
        self._poll_resources()
        self._poll_nodes()
        self._poll_devices_network()
        self._poll_usb()
        self._poll_mail()

    def _run_bg(self, work: Callable[[], None]) -> None:
        threading.Thread(target=work, daemon=True).start()

    def _poll_resources(self) -> None:
        def work():
            text = self._format_resources()
            QTimer.singleShot(0, lambda: self.lbl_resources.setText(text))

        self._run_bg(work)

    def _format_resources(self) -> str:
        cpu_pct, ram_pct, gpu_pct = None, None, None
        diag = _safe_call(lambda: __import__("hardware_diag", fromlist=["diagnose"]).diagnose())
        if isinstance(diag, dict):
            cpu_pct = diag.get("cpu", {}).get("percent")
            ram_pct = diag.get("ram", {}).get("percent")
        try:
            out = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                capture_output=True, encoding="utf-8", errors="replace",
                text=True,
                timeout=2,
            )
            if out.returncode == 0 and out.stdout.strip().isdigit():
                gpu_pct = int(out.stdout.strip().split("\n")[0].strip())
        except Exception:
            gpu_pct = None

        def fmt(pct: Any, icon: str) -> str:
            if pct is None:
                return f"{icon} —"
            return f"{icon} {int(pct)} %"

        lines = [
            fmt(cpu_pct, "💻 CPU"),
            fmt(ram_pct, "🧠 RAM"),
            fmt(gpu_pct, "🎮 GPU"),
        ]
        return "\n".join(lines)

    def _poll_nodes(self) -> None:
        pc_ip = gc.cfg("node_pc_ip", "10.0.0.1")
        mini_ip = gc.cfg("node_minipc_ip", "10.0.0.2")

        def work():
            pc_ok = self._ping(pc_ip, 0.35)
            mini_ok = self._ping(mini_ip, 0.35)
            lines = [
                self._node_line("Puissance", pc_ip, pc_ok),
                self._node_line("Mini-PC (tête)", mini_ip, mini_ok),
            ]
            # Services rapides si Mini-PC en ligne
            if mini_ok:
                ollama_host = gc.cfg("ollama_host", "127.0.0.1:11434")
                if ":" in str(ollama_host):
                    host, port = str(ollama_host).rsplit(":", 1)
                    svc = self._socket_ok(host.strip(), int(port))
                    lines.append(f"  Ollama ({host}): {'en ligne' if svc else 'hors ligne'}")
            text = "\n".join(lines)
            QTimer.singleShot(0, lambda: self.lbl_nodes.setText(text))

        self._run_bg(work)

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

    def _poll_devices_network(self) -> None:
        def work():
            dev_text = self._format_devices()
            net_text = self._format_network()
            QTimer.singleShot(0, lambda: self.lbl_devices.setText(dev_text))
            QTimer.singleShot(0, lambda: self.lbl_network.setText(net_text))

        self._run_bg(work)

    def _format_devices(self) -> str:
        lines: list[str] = []
        try:
            from devices import list_cameras, list_audio_devices

            cams = list_cameras()
            for c in cams[:4]:
                lines.append(f"📷 {c.get('name', 'Caméra')} ✓")
            if not cams:
                lines.append("📷 Aucune caméra détectée")

            audio = list_audio_devices()
            if isinstance(audio, dict) and not audio.get("error"):
                mics = audio.get("mics", [])[:2]
                spk = audio.get("speakers", [])[:2]
                for m in mics:
                    lines.append(f"🎤 {m.get('name', 'Micro')[:28]} ✓")
                for s in spk:
                    lines.append(f"🔊 {s.get('name', 'Enceinte')[:28]} ✓")
            elif isinstance(audio, dict) and audio.get("error"):
                lines.append(f"🎤 Audio : {audio['error'][:60]}")
        except Exception as exc:
            lines.append(f"Périphériques : {exc}")
        return "\n".join(lines) if lines else "Aucun périphérique"

    def _format_network(self) -> str:
        lines: list[str] = []
        try:
            from network_devices import wifi_status

            st = wifi_status()
            if isinstance(st, dict):
                if st.get("ok"):
                    data = st.get("result") if isinstance(st.get("result"), dict) else st
                    if data.get("connected") and data.get("ssid"):
                        sig = data.get("signal")
                        backend = data.get("backend", "")
                        sig_txt = f" ({sig}%)" if sig is not None else ""
                        lines.append(f"📶 Wi-Fi : {data['ssid']}{sig_txt} [{backend}]")
                    else:
                        lines.append(f"📶 Wi-Fi : non connecté [{data.get('backend', '')}]")
                else:
                    lines.append(f"📶 Wi-Fi : {st.get('error', 'erreur')[:50]}")
        except Exception as exc:
            lines.append(f"📶 Wi-Fi : {exc}")

        try:
            from bluetooth_devices import bt_status

            bt = bt_status()
            if isinstance(bt, dict) and bt.get("ok"):
                data = bt.get("result") if isinstance(bt.get("result"), dict) else bt
                connected = data.get("connected_devices") or []
                paired = data.get("paired_count", 0)
                if connected:
                    names = ", ".join(
                        d.get("name", str(d)) if isinstance(d, dict) else str(d)
                        for d in connected[:2]
                    )
                    lines.append(f"📡 BT connecté : {names}")
                else:
                    lines.append(f"📡 BT : {paired} appairé(s)")
            elif isinstance(bt, dict):
                lines.append(f"📡 BT : {bt.get('error', '—')[:40]}")
        except Exception:
            lines.append("📡 BT : module indisponible")

        return "\n".join(lines) if lines else "Réseau : —"

    def _poll_usb(self) -> None:
        def work():
            text = self._format_usb()
            QTimer.singleShot(0, lambda: self.lbl_usb.setText(text))

        self._run_bg(work)

    def _format_usb(self) -> str:
        try:
            from usb_watch import scan

            data = scan()
            if not isinstance(data, dict):
                return "USB : scan indisponible"
            pnp = data.get("count_pnp", 0)
            open_c = data.get("count_open", 0)
            lines = [f"🔌 PnP caméra/USB : {pnp}", f"📷 Flux ouverts : {open_c}"]
            for d in (data.get("cameras_pnp") or [])[:3]:
                name = (d.get("name") or "Périphérique")[:32]
                lines.append(f"  · {name}")
            return "\n".join(lines)
        except Exception as exc:
            return f"USB : {exc}"

    def _poll_mail(self) -> None:
        def work():
            text = self._format_mail()
            QTimer.singleShot(0, lambda: self.lbl_mail.setText(text))

        self._run_bg(work)

    def _format_mail(self) -> str:
        try:
            from oauth_graph import graph_enabled, unread_count
            from oauth_qr import has_token

            if not graph_enabled() or not has_token("microsoft"):
                return "✉ Graph : non connecté"
            res = unread_count(folder="INBOX")
            if not res.get("ok"):
                return f"✉ Graph : {str(res.get('error', '—'))[:48]}"
            unread = int(res.get("unread") or 0)
            total = int(res.get("total") or 0)
            try:
                from core.mail_unread_state import should_notify, update_unread

                update_unread(unread)
                if should_notify(unread):
                    try:
                        from gaia_notify import mail_unread_event
                        from oauth_graph import profile

                        mailbox = ""
                        prof = profile()
                        if prof.get("ok"):
                            mailbox = prof.get("mail") or ""
                        mail_unread_event(unread, mailbox)
                    except Exception:
                        pass
            except Exception:
                pass
            badge = f"🔴 {unread}" if unread else "✅ 0"
            return f"✉ Boîte : {badge} non lu · {total} total"
        except Exception as exc:
            return f"✉ Courriel : {str(exc)[:48]}"
