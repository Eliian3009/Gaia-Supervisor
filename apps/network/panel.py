"""Network app panel: Wi-Fi and Bluetooth controls."""
from __future__ import annotations

import inspect
from importlib import import_module
from typing import Any

from PyQt6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel, json_dumps, simple_ui_enabled


class NetworkPanel(BaseAppPanel):
    """Tabs for Wi-Fi and Bluetooth device management."""

    APP_ID = "network"
    TITLE = "Réseau"
    DESCRIPTION = "Scan, statut et actions Wi-Fi / Bluetooth locales."
    ICON = "🌐"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_wifi_result: dict[str, Any] | None = None
        self._last_bt_result: dict[str, Any] | None = None
        self._wifi_backend = ""
        self._rust_available = False
        self._init_backend_prefs()
        self._check_rust_bridge()
        self._build_ui()

    def _check_rust_bridge(self) -> None:
        """Vérifie si le bridge Rust FFI est disponible."""
        try:
            from modules.gaia_rust_bridge import is_rust_available
            self._rust_available = is_rust_available()
        except Exception:
            self._rust_available = False

    def _init_backend_prefs(self) -> None:
        try:
            from core.network_backend_pref import apply_backend_env, hardware_detected

            apply_backend_env()
            self._hw_available = hardware_detected()
        except Exception:
            self._hw_available = False

    def _apply_backend_from_ui(self) -> None:
        try:
            from core.network_backend_pref import apply_backend_env

            apply_backend_env()
        except Exception as exc:
            self.set_status(f"Backend réseau: {exc}", False)

    def _build_backend_row(self, layout: QVBoxLayout) -> None:
        row = QHBoxLayout()
        self.backend_label = QLabel()
        self.backend_label.setObjectName("muted")
        row.addWidget(self.backend_label)
        self._refresh_backend_label()

        # --- Switch Trust=0 / Trust=1 (Autopilot autonome) + voyant ---
        self.trust_dot = QLabel()
        self.trust_dot.setFixedSize(14, 14)
        self.trust_dot.setObjectName("trust_dot")
        row.addWidget(self.trust_dot)

        self.trust_btn = QPushButton()
        self.trust_btn.setCheckable(True)
        self.trust_btn.clicked.connect(self._toggle_trust)
        self.trust_btn.setToolTip(
            "Trust=0 : aucune mutation sans confirmation. "
            "Trust=1 : Autopilot autonome (orca/openship mutent via la boucle agent_loop)."
        )
        row.addWidget(self.trust_btn)

        row.addStretch()
        layout.addLayout(row)
        self._refresh_trust_btn()

    def _trust_state(self) -> bool:
        """True si Trust=1 (Autopilot autonome actif)."""
        try:
            from core import autopilot as ap

            return bool(ap.is_enabled() and ap.status().get("policy") == "autonomous")
        except Exception:
            return False

    def _refresh_trust_btn(self) -> None:
        on = self._trust_state()
        self.trust_btn.setChecked(on)
        self.trust_btn.setText(f"Trust={'1' if on else '0'} (Autopilot {'ON' if on else 'OFF'})")
        self.trust_btn.setObjectName("primary" if on else "")
        # Voyant d'état : vert (Trust=1) / orange (Trust=0 bloquant)
        color = "#27ae60" if on else "#e67e22"
        self.trust_dot.setStyleSheet(
            f"QLabel#trust_dot{{background:{color};border-radius:7px;"
            f"border:1px solid rgba(0,0,0,0.35);}}"
        )
        self.trust_dot.setToolTip("Vert = Trust=1 (Autopilot ON) · Orange = Trust=0 (bloquant)")

    def _toggle_trust(self) -> None:
        try:
            from core import autopilot as ap

            if self.trust_btn.isChecked():
                r = ap.enable(interval_sec=15.0)
                ok = bool(r.get("ok"))
                msg = "Trust=1 : Autopilot autonome ACTIVÉ." if ok else f"Échec: {r.get('error')}"
            else:
                ap.kill_switch(on=True)
                ap.disable()
                ok = True
                msg = "Trust=0 : Autopilot COUPÉ (kill-switch)."
            self.set_status(msg, ok)
        except Exception as exc:
            self.set_status(f"Trust switch: {exc}", False)
        self._refresh_trust_btn()

    def _refresh_backend_label(self) -> None:
        try:
            from core.network_backend_pref import apply_backend_env

            backend = apply_backend_env()
            if backend == "windows":
                self.backend_label.setText("Backend réseau : matériel Windows (réel)")
            elif backend == "unavailable":
                self.backend_label.setText(
                    "Backend réseau : indisponible (Windows + netsh requis)"
                )
            else:
                rust = " · Rust FFI" if self._rust_available else " · Python (DLL absente)"
                self.backend_label.setText(f"Backend réseau : {backend}{rust}")
        except Exception as exc:
            self.backend_label.setText(f"Backend réseau : {exc}")

    def _build_ui(self) -> None:
        if not simple_ui_enabled():
            self._build_backend_row(self.body_layout)

        if simple_ui_enabled():
            self.add_action_row(
                [("📡 Scanner", self._wifi_scan), ("🔗 Connecter", self._wifi_connect)],
                [("Déconnecter", self._wifi_disconnect)],
                tooltip_map={
                    "📡 Scanner": "Scanner les réseaux Wi-Fi disponibles",
                    "🔗 Connecter": "Se connecter au réseau Wi-Fi sélectionné",
                    "Déconnecter": "Se déconnecter du réseau Wi-Fi actuel",
                },
            )
            self.install_simple_result_area("Sélectionnez un réseau puis connectez-vous — confirmation Trust si besoin.")

        tabs = QTabWidget()
        tabs.addTab(self._wifi_tab(), "Wi-Fi")
        tabs.addTab(self._bt_tab(), "Bluetooth")
        tabs.addTab(self._usb_tab(), "USB")
        tabs.addTab(self._health_tab(), "Santé")
        if simple_ui_enabled():
            self.add_expert_section(tabs, "Détails Wi-Fi / Bluetooth / USB")
        else:
            self.body_layout.addWidget(tabs, 1)

    def _wifi_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        self.wifi_status = QLabel("Statut Wi-Fi inconnu")
        self.wifi_status.setObjectName("muted")
        layout.addWidget(self.wifi_status)
        self.wifi_list = QListWidget()
        self.wifi_list.currentItemChanged.connect(self._on_wifi_selection)
        layout.addWidget(self.wifi_list, 1)
        row = QHBoxLayout()
        scan = QPushButton("Scanner")
        scan.setToolTip("Scanner les réseaux Wi-Fi disponibles")
        scan.clicked.connect(self._wifi_scan)
        row.addWidget(scan)
        connect = QPushButton("Connecter")
        connect.setToolTip("Connecter au réseau Wi-Fi sélectionné")
        connect.clicked.connect(self._wifi_connect)
        row.addWidget(connect)
        disconnect = QPushButton("Déconnecter")
        disconnect.setToolTip("Déconnecter du réseau Wi-Fi actuel")
        disconnect.clicked.connect(self._wifi_disconnect)
        row.addWidget(disconnect)
        self.wifi_force = QCheckBox("Forcer (avertissement)")
        self.wifi_force.setToolTip("Forcer la connexion sans confirmation Trust")
        row.addWidget(self.wifi_force)
        layout.addLayout(row)
        self.wifi_brut_btn = QPushButton("Brut")
        self.wifi_brut_btn.setCheckable(True)
        self.wifi_brut_btn.setToolTip("Afficher la réponse JSON brute du dernier scan")
        self.wifi_brut_btn.toggled.connect(self._toggle_wifi_brut)
        layout.addWidget(self.wifi_brut_btn)
        self.wifi_brut = QPlainTextEdit()
        self.wifi_brut.setReadOnly(True)
        self.wifi_brut.setVisible(False)
        self.wifi_brut.setMaximumHeight(100)
        layout.addWidget(self.wifi_brut)
        return page

    def _bt_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        self.bt_status = QLabel("Statut Bluetooth inconnu")
        self.bt_status.setObjectName("muted")
        layout.addWidget(self.bt_status)
        self.bt_list = QListWidget()
        self.bt_list.currentItemChanged.connect(self._on_bt_selection)
        layout.addWidget(self.bt_list, 1)
        row = QHBoxLayout()
        for label, handler, tip in [
            ("Scanner", self._bt_scan, "Scanner les appareils Bluetooth disponibles"),
            ("Appairer", self._bt_pair, "Appairer un nouvel appareil Bluetooth"),
            ("Sync", self._bt_sync, "Synchroniser la liste des appareils Bluetooth"),
            ("Connecter", self._bt_connect, "Connecter à un appareil Bluetooth appairé"),
            ("Déconnecter", self._bt_disconnect, "Déconnecter de l'appareil Bluetooth"),
        ]:
            btn = QPushButton(label)
            btn.setToolTip(tip)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.bt_force = QCheckBox("Forcer (avertissement)")
        self.bt_force.setToolTip("Forcer l'appairage ou la connexion sans confirmation Trust")
        row.addWidget(self.bt_force)
        layout.addLayout(row)
        self.bt_brut_btn = QPushButton("Brut")
        self.bt_brut_btn.setCheckable(True)
        self.bt_brut_btn.setToolTip("Afficher la réponse JSON brute du dernier scan Bluetooth")
        self.bt_brut_btn.toggled.connect(self._toggle_bt_brut)
        layout.addWidget(self.bt_brut_btn)
        self.bt_brut = QPlainTextEdit()
        self.bt_brut.setReadOnly(True)
        self.bt_brut.setVisible(False)
        self.bt_brut.setMaximumHeight(100)
        layout.addWidget(self.bt_brut)
        return page

    def _usb_tab(self) -> QWidget:
        """Onglet USB — scan de périphériques via bridge Rust."""
        page = QWidget()
        layout = QVBoxLayout(page)
        self.usb_status = QLabel("Périphériques USB — prêt")
        self.usb_status.setObjectName("muted")
        layout.addWidget(self.usb_status)
        self.usb_list = QListWidget()
        layout.addWidget(self.usb_list, 1)
        row = QHBoxLayout()
        scan_btn = QPushButton("🔍 Scanner USB")
        scan_btn.setToolTip("Scanner les périphériques USB (bridge Rust)")
        scan_btn.clicked.connect(self._usb_scan)
        row.addWidget(scan_btn)
        layout.addLayout(row)
        self.usb_brut_btn = QPushButton("Brut")
        self.usb_brut_btn.setCheckable(True)
        self.usb_brut_btn.setToolTip("Afficher la réponse JSON brute du scan USB")
        self.usb_brut_btn.toggled.connect(self._toggle_usb_brut)
        layout.addWidget(self.usb_brut_btn)
        self.usb_brut = QPlainTextEdit()
        self.usb_brut.setReadOnly(True)
        self.usb_brut.setVisible(False)
        self.usb_brut.setMaximumHeight(100)
        layout.addWidget(self.usb_brut)
        return page

    def _health_tab(self) -> QWidget:
        """Onglet Santé — télémétrie / diagnostic réseau (Rust si disponible)."""
        page = QWidget()
        layout = QVBoxLayout(page)
        self.net_health_status = QLabel("Télémétrie réseau — prêt")
        self.net_health_status.setObjectName("muted")
        layout.addWidget(self.net_health_status)
        self.net_health_detail = QPlainTextEdit()
        self.net_health_detail.setReadOnly(True)
        layout.addWidget(self.net_health_detail, 1)
        btn = QPushButton("Rafraîchir télémétrie")
        btn.setToolTip(
            "Lire la télémétrie et le diagnostic réseau (bibliothèque Rust, sinon Python)"
        )
        btn.clicked.connect(self._refresh_network_health)
        layout.addWidget(btn)
        return page

    def _refresh_network_health(self) -> None:
        """Lecture seule : télémétrie + diagnostic via le pont FFI."""
        try:
            from modules.gaia_rust_bridge import network_diagnostic, network_telemetry

            tel = network_telemetry()
            diag = network_diagnostic()
        except Exception as exc:
            self.net_health_status.setText(f"Télémétrie indisponible : {exc}")
            return
        backend = tel.get("backend") or diag.get("backend") or "?"
        t = tel.get("telemetry") if tel.get("ok") else {}
        d = diag.get("diagnostic") if diag.get("ok") else {}
        if not isinstance(t, dict):
            t = {}
        if not isinstance(d, dict):
            d = {}
        conn = t.get("connectivity", "—")
        n_if = t.get("interfaces_count", "—")
        status = d.get("status", "—")
        summary = f"Santé {status} · {n_if} interface(s) · {conn} [{backend}]"
        self.net_health_status.setText(summary)
        lines = [
            f"backend: {backend}",
            f"source: {t.get('source', '—')}",
            f"IP primaire: {t.get('primary_ip') or '—'}",
            f"Wi-Fi: {t.get('wifi_state', '—')}",
            f"Bluetooth: {t.get('bluetooth_state', '—')}",
        ]
        for issue in d.get("issues") or []:
            if isinstance(issue, dict):
                lines.append(f"• {issue.get('severity', '')}: {issue.get('message', '')}")
        self.net_health_detail.setPlainText("\n".join(lines))
        self.set_status(summary, bool(tel.get("ok")))

    def _toggle_usb_brut(self, visible: bool) -> None:
        self.usb_brut.setVisible(visible)

    def _usb_scan(self) -> None:
        """Scan USB via bridge Rust (fallback Python si DLL absente)."""
        try:
            from modules.gaia_rust_bridge import usb_scan
            res = self._normalize(usb_scan())
        except Exception as e:
            res = {"ok": False, "error": f"Bridge USB indisponible: {e}"}

        self.usb_list.clear()
        if res.get("ok"):
            devices = res.get("result", {}).get("devices", [])
            for dev in devices:
                label = dev.get("name", str(dev)) if isinstance(dev, dict) else str(dev)
                self.usb_list.addItem(label)
            self.usb_status.setText(f"{self.usb_list.count()} périphérique(s) USB.")
            self.set_status(f"{self.usb_list.count()} périphérique(s) USB.", True)
        else:
            self.usb_status.setText(res.get("error", "Scan USB impossible"))
            self.set_status(res.get("error", "Scan USB impossible"), False)

    def _confirm_force(self, action: str) -> bool:
        return (
            QMessageBox.warning(
                self,
                "Gaia Trust=0",
                f"Action forcée : {action}\nContinuer ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            == QMessageBox.StandardButton.Yes
        )

    def _network_module(self):
        """Retourne le module réseau (bridge Rust en priorité, fallback Python)."""
        try:
            # Bridge Rust FFI avec fallback Python intégré
            import modules.gaia_rust_bridge as bridge
            return bridge
        except Exception:
            pass

        try:
            return import_module("network_devices")
        except Exception:
            try:
                return import_module("modules.network_devices")
            except Exception as _e:
                try:
                    from core.defect_log import log_defect
                    log_defect("import network_devices", _e)
                except Exception:
                    pass
                raise

    def _bt_module(self):
        """Retourne le module Bluetooth (bridge Rust en priorité, fallback Python)."""
        try:
            # Bridge Rust FFI avec fallback Python intégré
            import modules.gaia_rust_bridge as bridge
            return bridge
        except Exception:
            pass

        try:
            return import_module("bluetooth_devices")
        except Exception:
            try:
                return import_module("modules.bluetooth_devices")
            except Exception as _e:
                try:
                    from core.defect_log import log_defect
                    log_defect("import bluetooth_devices", _e)
                except Exception:
                    pass
                raise

    def _call(self, module: str, fn_name: str, **kwargs: Any) -> dict[str, Any]:
        try:
            mod = self._network_module() if module == "network" else self._bt_module()
            fn = getattr(mod, fn_name)
            try:
                sig = inspect.signature(fn)
                accepted = {k: v for k, v in kwargs.items() if k in sig.parameters}
                return self._normalize(fn(**accepted))
            except TypeError:
                return self._normalize(fn())
        except Exception as exc:
            if module == "bt" and fn_name in ("bt_scan", "bt_status"):
                try:
                    return self._normalize({"devices": self._network_module().bluetooth_devices()})
                except Exception:
                    pass
            return {"ok": False, "error": str(exc)}

    def _normalize(self, value: Any) -> dict[str, Any]:
        if isinstance(value, dict) and "ok" in value:
            return value
        if isinstance(value, dict) and "error" in value:
            return {"ok": False, "error": value["error"]}
        return {"ok": True, "result": value}

    def _selected_wifi_ssid(self) -> str:
        item = self.wifi_list.currentItem()
        if not item:
            return ""
        text = item.data(32) or item.text()
        if isinstance(text, dict):
            return text.get("ssid", "")
        return str(text).split("  ")[0].strip()

    def _selected_bt_id(self) -> str:
        item = self.bt_list.currentItem()
        if not item:
            return ""
        return str(item.data(32) or item.text()).strip()

    def _wifi_status_text(self, res: dict[str, Any]) -> str:
        if not res.get("ok"):
            return str(res.get("error", "Statut Wi-Fi inconnu"))
        payload = res.get("result") if isinstance(res.get("result"), dict) else res
        if payload.get("connected") and payload.get("ssid"):
            sig = payload.get("signal")
            backend = payload.get("backend", self._wifi_backend)
            text = f"Connecté : {payload['ssid']}"
            if sig is not None:
                text += f" ({sig}%)"
            if backend:
                text += f" [{backend}]"
            return text
        backend = payload.get("backend", self._wifi_backend)
        return f"Non connecte{f' [{backend}]' if backend else ''}"

    def _bt_status_text(self, res: dict[str, Any]) -> str:
        if not res.get("ok"):
            return str(res.get("error", "Statut Bluetooth inconnu"))
        payload = res.get("result") if isinstance(res.get("result"), dict) else res
        connected = payload.get("connected_devices") or []
        if connected:
            names = ", ".join(
                d.get("name", str(d)) if isinstance(d, dict) else str(d)
                for d in connected[:3]
            )
            return f"Connecté : {names}"
        count = self.bt_list.count()
        if count:
            return f"{count} appareil(s) visible(s)"
        paired = payload.get("paired_count")
        if paired is not None:
            backend = payload.get("backend", "")
            suffix = f" [{backend}]" if backend else ""
            return f"{paired} appareil(s) appairé(s){suffix}"
        return self.format_user_result(res)

    def _wifi_network_preview(self, net: dict[str, Any]) -> str:
        ssid = net.get("ssid", "(sans ssid)")
        signal = net.get("signal", "?")
        auth = net.get("auth") or net.get("security", "—")
        backend = net.get("backend") or self._wifi_backend or "—"
        return "\n".join(
            [
                f"SSID: {ssid}",
                f"Signal: {signal}%",
                f"Auth: {auth}",
                f"Backend: {backend}",
            ]
        )

    def _bt_device_preview(self, dev: Any) -> str:
        if isinstance(dev, dict):
            name = dev.get("name") or dev.get("address") or str(dev)
            address = dev.get("address") or dev.get("mac") or "—"
            paired = "oui" if dev.get("paired") else "non"
            connected = "oui" if dev.get("connected") else "non"
            return "\n".join(
                [
                    f"Appareil: {name}",
                    f"Adresse: {address}",
                    f"Appaire: {paired}",
                    f"Connecté : {connected}",
                ]
            )
        return str(dev)

    def _store_wifi_result(self, res: dict[str, Any]) -> None:
        self._last_wifi_result = res
        if self.wifi_brut_btn.isChecked():
            self.wifi_brut.setPlainText(json_dumps(res))

    def _store_bt_result(self, res: dict[str, Any]) -> None:
        self._last_bt_result = res
        if self.bt_brut_btn.isChecked():
            self.bt_brut.setPlainText(json_dumps(res))

    def _toggle_wifi_brut(self, visible: bool) -> None:
        self.wifi_brut.setVisible(visible)
        if visible and self._last_wifi_result is not None:
            self.wifi_brut.setPlainText(json_dumps(self._last_wifi_result))

    def _toggle_bt_brut(self, visible: bool) -> None:
        self.bt_brut.setVisible(visible)
        if visible and self._last_bt_result is not None:
            self.bt_brut.setPlainText(json_dumps(self._last_bt_result))

    def _on_wifi_selection(self) -> None:
        item = self.wifi_list.currentItem()
        if not item:
            return
        data = item.data(32)
        if isinstance(data, dict):
            self.emit_preview(self._wifi_network_preview(data))

    def _on_bt_selection(self) -> None:
        item = self.bt_list.currentItem()
        if not item:
            return
        data = item.data(32)
        if data is not None:
            self.emit_preview(self._bt_device_preview(data))

    def refresh(self) -> None:
        self._wifi_status()
        self._bt_status()
        self._refresh_network_health()

    def _wifi_status(self) -> None:
        res = self._call("network", "wifi_status")
        self._store_wifi_result(res)
        self.wifi_status.setText(self._wifi_status_text(res))

    def _wifi_scan(self) -> None:
        from core.live_status import scan_status_text

        self.wifi_status.setText(
            scan_status_text(scanning=True, count=None, error=None, kind="réseau(x) Wi-Fi")
        )
        res = self._call("network", "wifi_networks")
        self._store_wifi_result(res)
        self.wifi_list.clear()
        if res.get("ok"):
            self._wifi_backend = res.get("backend") or ""
            networks = res.get("result") or res.get("networks") or res.get("wifi") or []
            for net in networks:
                if isinstance(net, dict):
                    label = f"{net.get('ssid', '(sans ssid)')}  {net.get('signal', '?')}%  {net.get('auth', '')}"
                    net_data = dict(net)
                    if self._wifi_backend and "backend" not in net_data:
                        net_data["backend"] = self._wifi_backend
                else:
                    label = str(net)
                    net_data = net
                self.wifi_list.addItem(label)
                self.wifi_list.item(self.wifi_list.count() - 1).setData(32, net_data)
            msg = scan_status_text(
                scanning=False, count=self.wifi_list.count(), error=None, kind="réseau(x) Wi-Fi"
            )
            self.wifi_status.setText(msg)
            if hasattr(self, "friendly_result"):
                self.present_result("Scan Wi-Fi", {**res, "preview": msg})
            else:
                self.set_status(msg, True)
            if self.wifi_list.count():
                self.wifi_list.setCurrentRow(0)
        else:
            err = res.get("error", "scan Wi-Fi impossible")
            self.wifi_status.setText(
                scan_status_text(scanning=False, count=None, error=err, kind="réseau(x) Wi-Fi")
            )
            if hasattr(self, "friendly_result"):
                self.present_result("Scan Wi-Fi", res)
            else:
                self.set_status(err, False)
        if res.get("ok"):
            self._wifi_status()

    def _wifi_connect(self) -> None:
        self._apply_backend_from_ui()
        ssid = self._selected_wifi_ssid()
        if not ssid:
            ssid, ok = QInputDialog.getText(self, "Wi-Fi", "SSID")
            if not ok or not ssid:
                return
        password, _ = QInputDialog.getText(self, "Wi-Fi", "Mot de passe (optionnel)")
        force = self.wifi_force.isChecked()
        selected = self.wifi_list.currentItem()
        data = selected.data(32) if selected else {}
        needs_confirm = bool(isinstance(data, dict) and data.get("needs_confirm"))
        if (needs_confirm or force) and not self._confirm_force(f"connexion Wi-Fi à {ssid}"):
            return
        kwargs = {"ssid": ssid, "password": password, "force": force}
        if force:
            try:
                from core.confirm_tokens import issue_token

                kwargs["confirm_token"] = issue_token("wifi_force", ssid)
            except Exception:
                pass
        res = self._call("network", "wifi_connect", **kwargs)
        if not res.get("ok") and force:
            try:
                from modules.network_force_recovery import recover_wifi_connect

                nd = self._network_module()
                res = recover_wifi_connect(
                    ssid,
                    password,
                    force,
                    res,
                    lambda **kw: self._normalize(nd.wifi_connect(**kw)),
                    lambda **kw: self._normalize(nd.wifi_networks(**kw)),
                    lambda **kw: self._normalize(nd.wifi_disconnect(**kw)),
                )
                if res.get("recovery"):
                    self.set_status(
                        res.get("recovery_detail", "Connexion récupérée après forçage."),
                        True,
                    )
            except Exception as exc:
                res = {"ok": False, "error": f"Récupération impossible: {exc}"}
        self._store_wifi_result(res)
        if hasattr(self, "friendly_result"):
            self.present_result("Connexion Wi-Fi", res)
        else:
            self.set_status(self.format_user_result(res), bool(res.get("ok")))
        self._wifi_status()

    def _wifi_disconnect(self) -> None:
        if self.wifi_force.isChecked() and not self._confirm_force("déconnexion Wi-Fi"):
            return
        res = self._call("network", "wifi_disconnect", force=self.wifi_force.isChecked())
        self._store_wifi_result(res)
        if hasattr(self, "friendly_result"):
            self.present_result("Déconnexion Wi-Fi", res)
        else:
            self.set_status(self.format_user_result(res), bool(res.get("ok")))
        self._wifi_status()

    def _bt_status(self) -> None:
        res = self._call("bt", "bt_status")
        self._store_bt_result(res)
        self.bt_status.setText(self._bt_status_text(res))

    def _bt_scan(self) -> None:
        res = self._call("bt", "bt_scan")
        self._store_bt_result(res)
        self.bt_list.clear()
        if res.get("ok"):
            devices = res.get("result") or res.get("devices") or []
            for dev in devices:
                label = dev.get("name", str(dev)) if isinstance(dev, dict) else str(dev)
                self.bt_list.addItem(label)
                self.bt_list.item(self.bt_list.count() - 1).setData(32, dev)
            self.set_status(f"{self.bt_list.count()} appareils Bluetooth.", True)
            if self.bt_list.count():
                self.bt_list.setCurrentRow(0)
        else:
            self.set_status(res.get("error", "scan Bluetooth impossible"), False)
        self._bt_status()

    def _bt_action(self, fn_name: str) -> None:
        self._apply_backend_from_ui()
        device = self._selected_bt_id()
        if not device:
            device, ok = QInputDialog.getText(self, "Bluetooth", "Nom / adresse appareil")
            if not ok or not device:
                return
        force = self.bt_force.isChecked()
        if force and not self._confirm_force(f"{fn_name} Bluetooth : {device}"):
            return
        res = self._call("bt", fn_name, device=device, name=device, address=device, force=force)
        if not res.get("ok") and force:
            try:
                from modules.network_force_recovery import recover_bt_action

                bt = self._bt_module()
                res = recover_bt_action(
                    fn_name,
                    device,
                    force,
                    res,
                    lambda **kw: self._normalize(getattr(bt, fn_name)(**kw)),
                    lambda **kw: self._normalize(bt.bt_scan(**kw)),
                )
                if res.get("recovery"):
                    self.set_status(
                        res.get("recovery_detail", "Action Bluetooth récupérée."),
                        True,
                    )
            except Exception as exc:
                res = {"ok": False, "error": f"Récupération impossible: {exc}"}
        self._store_bt_result(res)
        self.set_status(self.format_user_result(res), bool(res.get("ok")))
        self._bt_status()

    def _bt_pair(self) -> None:
        self._bt_action("bt_pair")

    def _bt_sync(self) -> None:
        self._bt_action("bt_sync")

    def _bt_connect(self) -> None:
        self._bt_action("bt_connect")

    def _bt_disconnect(self) -> None:
        self._bt_action("bt_disconnect")
