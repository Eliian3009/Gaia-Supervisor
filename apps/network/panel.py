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

from apps.base import BaseAppPanel, json_dumps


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
        self._build_ui()

    def _build_ui(self) -> None:
        tabs = QTabWidget()
        tabs.addTab(self._wifi_tab(), "Wi-Fi")
        tabs.addTab(self._bt_tab(), "Bluetooth")
        self.body_layout.addWidget(tabs)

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
        scan.clicked.connect(self._wifi_scan)
        row.addWidget(scan)
        connect = QPushButton("Connecter")
        connect.clicked.connect(self._wifi_connect)
        row.addWidget(connect)
        disconnect = QPushButton("Déconnecter")
        disconnect.clicked.connect(self._wifi_disconnect)
        row.addWidget(disconnect)
        self.wifi_force = QCheckBox("Forcer (avertissement)")
        row.addWidget(self.wifi_force)
        layout.addLayout(row)
        self.wifi_brut_btn = QPushButton("Brut")
        self.wifi_brut_btn.setCheckable(True)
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
        for label, handler in [
            ("Scanner", self._bt_scan),
            ("Appairer", self._bt_pair),
            ("Sync", self._bt_sync),
            ("Connecter", self._bt_connect),
            ("Déconnecter", self._bt_disconnect),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        self.bt_force = QCheckBox("Forcer (avertissement)")
        row.addWidget(self.bt_force)
        layout.addLayout(row)
        self.bt_brut_btn = QPushButton("Brut")
        self.bt_brut_btn.setCheckable(True)
        self.bt_brut_btn.toggled.connect(self._toggle_bt_brut)
        layout.addWidget(self.bt_brut_btn)
        self.bt_brut = QPlainTextEdit()
        self.bt_brut.setReadOnly(True)
        self.bt_brut.setVisible(False)
        self.bt_brut.setMaximumHeight(100)
        layout.addWidget(self.bt_brut)
        return page

    def _confirm_force(self, action: str) -> bool:
        return (
            QMessageBox.warning(
                self,
                "Gaia Trust=0",
                f"Action forcee: {action}\nContinuer ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            == QMessageBox.StandardButton.Yes
        )

    def _network_module(self):
        return import_module("network_devices")

    def _bt_module(self):
        return import_module("bluetooth_devices")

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
            text = f"Connecte: {payload['ssid']}"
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
            return f"Connecte: {names}"
        count = self.bt_list.count()
        if count:
            return f"{count} appareil(s) visible(s)"
        paired = payload.get("paired_count")
        if paired is not None:
            backend = payload.get("backend", "")
            suffix = f" [{backend}]" if backend else ""
            return f"{paired} appareil(s) appaire(s){suffix}"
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
                    f"Connecte: {connected}",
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

    def _wifi_status(self) -> None:
        res = self._call("network", "wifi_status")
        self._store_wifi_result(res)
        self.wifi_status.setText(self._wifi_status_text(res))

    def _wifi_scan(self) -> None:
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
            self.set_status(f"{self.wifi_list.count()} reseaux Wi-Fi.", True)
            if self.wifi_list.count():
                self.wifi_list.setCurrentRow(0)
        else:
            self.set_status(res.get("error", "scan Wi-Fi impossible"), False)
        self._wifi_status()

    def _wifi_connect(self) -> None:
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
        if (needs_confirm or force) and not self._confirm_force(f"connexion Wi-Fi a {ssid}"):
            return
        kwargs = {"ssid": ssid, "password": password, "force": force}
        if force:
            try:
                from core.confirm_tokens import issue_token

                kwargs["confirm_token"] = issue_token("wifi_force", ssid)
            except Exception:
                pass
        res = self._call("network", "wifi_connect", **kwargs)
        self._store_wifi_result(res)
        self.set_status(self.format_user_result(res), bool(res.get("ok")))
        self._wifi_status()

    def _wifi_disconnect(self) -> None:
        if self.wifi_force.isChecked() and not self._confirm_force("deconnexion Wi-Fi"):
            return
        res = self._call("network", "wifi_disconnect", force=self.wifi_force.isChecked())
        self._store_wifi_result(res)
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
        device = self._selected_bt_id()
        if not device:
            device, ok = QInputDialog.getText(self, "Bluetooth", "Nom / adresse appareil")
            if not ok or not device:
                return
        force = self.bt_force.isChecked()
        if force and not self._confirm_force(f"{fn_name} Bluetooth: {device}"):
            return
        res = self._call("bt", fn_name, device=device, name=device, address=device, force=force)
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
