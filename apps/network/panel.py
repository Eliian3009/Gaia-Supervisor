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
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel


class NetworkPanel(BaseAppPanel):
    """Tabs for Wi-Fi and Bluetooth device management."""

    APP_ID = "network"
    TITLE = "Réseau"
    DESCRIPTION = "Scan, statut et actions Wi-Fi / Bluetooth locales."
    ICON = "🌐"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._wifi_connected_ssid: str | None = None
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
        self.wifi_status.setWordWrap(True)
        layout.addWidget(self.wifi_status)
        self.wifi_list = QListWidget()
        self.wifi_list.currentItemChanged.connect(self._on_wifi_selected)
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
        return page

    def _bt_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        self.bt_status = QLabel("Statut Bluetooth inconnu")
        self.bt_status.setObjectName("muted")
        self.bt_status.setWordWrap(True)
        layout.addWidget(self.bt_status)
        self.bt_list = QListWidget()
        self.bt_list.currentItemChanged.connect(self._on_bt_selected)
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

    @staticmethod
    def _wifi_row_label(net: dict[str, Any], connected_ssid: str | None) -> str:
        ssid = str(net.get("ssid") or "(sans ssid)")
        signal = net.get("signal")
        signal_s = f"{signal}%" if signal is not None else "?%"
        auth = net.get("auth") or net.get("security") or ""
        mark = "● " if connected_ssid and ssid == connected_ssid else ""
        return f"{mark}{ssid}  {signal_s}  {auth}".rstrip()

    @staticmethod
    def _bt_row_label(dev: dict[str, Any]) -> str:
        name = str(dev.get("name") or "Appareil")
        addr = str(dev.get("addr") or "")
        kind = str(dev.get("type") or "")
        flags: list[str] = []
        if dev.get("connected"):
            flags.append("connecte")
        elif dev.get("paired"):
            flags.append("appaire")
        else:
            flags.append("visible")
        if dev.get("sync_supported"):
            flags.append("sync")
        rssi = dev.get("rssi")
        rssi_s = f"  rssi={rssi}" if rssi is not None else ""
        kind_s = f"  {kind}" if kind else ""
        addr_s = f"  [{addr}]" if addr else ""
        return f"{name}{addr_s}{kind_s}  {' · '.join(flags)}{rssi_s}"

    def _apply_result(self, res: dict[str, Any], *, preview: bool = True) -> str:
        msg = self.format_user_result(res)
        if res.get("ok") and res.get("warning"):
            warn = str(res["warning"]).strip()
            if warn and warn not in msg:
                msg = f"{msg} — {warn}"
        self.set_status(msg, bool(res.get("ok")))
        if preview:
            self.emit_preview(msg)
        return msg

    def _selected_wifi_ssid(self) -> str:
        item = self.wifi_list.currentItem()
        if not item:
            return ""
        text = item.data(32) or item.text()
        if isinstance(text, dict):
            return str(text.get("ssid", "") or "")
        return str(text).split("  ")[0].lstrip("● ").strip()

    def _selected_bt_id(self) -> str:
        item = self.bt_list.currentItem()
        if not item:
            return ""
        data = item.data(32)
        if isinstance(data, dict):
            return str(data.get("addr") or data.get("name") or item.text()).strip()
        return str(data or item.text()).strip()

    def _on_wifi_selected(self, current, _previous=None) -> None:
        if not current:
            return
        data = current.data(32)
        if isinstance(data, dict):
            ssid = data.get("ssid") or "(sans ssid)"
            signal = data.get("signal")
            auth = data.get("auth") or data.get("security") or ""
            notes = data.get("notes") or ""
            parts = [f"Wi-Fi {ssid}"]
            if signal is not None:
                parts.append(f"signal {signal}%")
            if auth:
                parts.append(str(auth))
            if notes:
                parts.append(str(notes))
            self.emit_preview(" · ".join(parts))

    def _on_bt_selected(self, current, _previous=None) -> None:
        if not current:
            return
        data = current.data(32)
        if isinstance(data, dict):
            self.emit_preview(self._bt_row_label(data))

    def refresh(self) -> None:
        self._wifi_status()
        self._bt_status()
        if self.wifi_list.count() == 0:
            self._wifi_scan()
        else:
            self._relabel_wifi_list()
        if self.bt_list.count() == 0:
            self._bt_scan()
        else:
            self._relabel_bt_list()
        self.set_status("Statuts reseau rafraichis.", True)

    def _wifi_status(self) -> None:
        res = self._call("network", "wifi_status")
        if res.get("ok"):
            self._wifi_connected_ssid = res.get("ssid") if res.get("connected") else None
        else:
            self._wifi_connected_ssid = None
        self.wifi_status.setText(self.format_user_result(res))

    def _relabel_wifi_list(self) -> None:
        for i in range(self.wifi_list.count()):
            item = self.wifi_list.item(i)
            data = item.data(32)
            if isinstance(data, dict):
                item.setText(self._wifi_row_label(data, self._wifi_connected_ssid))

    def _relabel_bt_list(self) -> None:
        for i in range(self.bt_list.count()):
            item = self.bt_list.item(i)
            data = item.data(32)
            if isinstance(data, dict):
                item.setText(self._bt_row_label(data))

    def _wifi_scan(self) -> None:
        res = self._call("network", "wifi_networks")
        self.wifi_list.clear()
        if res.get("ok"):
            # Keep status SSID marker in sync before painting rows.
            self._wifi_status()
            networks = res.get("result") or res.get("networks") or res.get("wifi") or []
            for net in networks:
                if isinstance(net, dict):
                    label = self._wifi_row_label(net, self._wifi_connected_ssid)
                    self.wifi_list.addItem(label)
                    self.wifi_list.item(self.wifi_list.count() - 1).setData(32, net)
                else:
                    self.wifi_list.addItem(str(net))
            self._apply_result(res)
        else:
            self._apply_result(res)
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
        kwargs: dict[str, Any] = {"ssid": ssid, "password": password, "force": force}
        if force:
            try:
                from core.confirm_tokens import issue_token

                kwargs["confirm_token"] = issue_token("wifi_force", ssid)
            except Exception as exc:
                self.set_status(f"Jeton Trust=0 indisponible: {exc}", False)
                return
        res = self._call("network", "wifi_connect", **kwargs)
        # Si le module demande une confirmation (SSID inconnu / sans mdp), proposer Forcer.
        if (
            not res.get("ok")
            and res.get("code") == "needs_confirm"
            and not force
            and self._confirm_force(f"forcer la connexion Wi-Fi a {ssid}")
        ):
            try:
                from core.confirm_tokens import issue_token

                token = issue_token("wifi_force", ssid)
            except Exception as exc:
                self.set_status(f"Jeton Trust=0 indisponible: {exc}", False)
                return
            res = self._call(
                "network",
                "wifi_connect",
                ssid=ssid,
                password=password,
                force=True,
                confirm_token=token,
            )
            self.wifi_force.setChecked(True)
        self._apply_result(res)
        self._wifi_status()
        self._relabel_wifi_list()

    def _wifi_disconnect(self) -> None:
        force = self.wifi_force.isChecked()
        if force and not self._confirm_force("deconnexion Wi-Fi"):
            return
        kwargs: dict[str, Any] = {"force": force}
        if force:
            try:
                from core.confirm_tokens import issue_token

                kwargs["confirm_token"] = issue_token("wifi_force", "disconnect")
            except Exception as exc:
                self.set_status(f"Jeton Trust=0 indisponible: {exc}", False)
                return
        res = self._call("network", "wifi_disconnect", **kwargs)
        self._apply_result(res)
        self._wifi_status()
        self._relabel_wifi_list()

    def _bt_status(self) -> None:
        res = self._call("bt", "bt_status")
        self.bt_status.setText(self.format_user_result(res))

    def _bt_scan(self) -> None:
        res = self._call("bt", "bt_scan")
        self.bt_list.clear()
        if res.get("ok"):
            devices = res.get("result") or res.get("devices") or []
            for dev in devices:
                if isinstance(dev, dict):
                    self.bt_list.addItem(self._bt_row_label(dev))
                    self.bt_list.item(self.bt_list.count() - 1).setData(32, dev)
                else:
                    self.bt_list.addItem(str(dev))
            self._apply_result(res)
        else:
            self._apply_result(res)
        self._bt_status()

    def _refresh_bt_rows_from_scan(self) -> None:
        """Recharge les lignes BT pour refléter paired/connected après une action."""
        res = self._call("bt", "bt_scan")
        if not res.get("ok"):
            self._bt_status()
            return
        by_addr = {}
        for dev in res.get("devices") or []:
            if isinstance(dev, dict) and dev.get("addr"):
                by_addr[str(dev["addr"]).upper()] = dev
        if self.bt_list.count() == 0:
            for dev in res.get("devices") or []:
                if isinstance(dev, dict):
                    self.bt_list.addItem(self._bt_row_label(dev))
                    self.bt_list.item(self.bt_list.count() - 1).setData(32, dev)
        else:
            for i in range(self.bt_list.count()):
                item = self.bt_list.item(i)
                data = item.data(32)
                if not isinstance(data, dict):
                    continue
                addr = str(data.get("addr") or "").upper()
                fresh = by_addr.get(addr)
                if fresh:
                    item.setData(32, fresh)
                    item.setText(self._bt_row_label(fresh))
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
        kwargs: dict[str, Any] = {
            "device": device,
            "name": device,
            "address": device,
            "force": force,
        }
        if force:
            try:
                from core.confirm_tokens import issue_token

                mod = self._bt_module()
                subject = device
                coerce = getattr(mod, "_coerce_addr", None)
                if callable(coerce):
                    clean = coerce(device, address=device, device=device, name=device)
                    if clean:
                        subject = clean
                kwargs["confirm_token"] = issue_token("bt_force", subject)
            except Exception as exc:
                self.set_status(f"Jeton Trust=0 indisponible: {exc}", False)
                return
        res = self._call("bt", fn_name, **kwargs)
        if (
            not res.get("ok")
            and res.get("code") == "needs_confirm"
            and not force
            and self._confirm_force(f"forcer {fn_name}: {device}")
        ):
            try:
                from core.confirm_tokens import issue_token

                mod = self._bt_module()
                subject = device
                coerce = getattr(mod, "_coerce_addr", None)
                if callable(coerce):
                    clean = coerce(device, address=device, device=device, name=device)
                    if clean:
                        subject = clean
                token = issue_token("bt_force", subject)
            except Exception as exc:
                self.set_status(f"Jeton Trust=0 indisponible: {exc}", False)
                return
            res = self._call(
                "bt",
                fn_name,
                device=device,
                name=device,
                address=device,
                force=True,
                confirm_token=token,
            )
            self.bt_force.setChecked(True)
        self._apply_result(res)
        self._refresh_bt_rows_from_scan()

    def _bt_pair(self) -> None:
        self._bt_action("bt_pair")

    def _bt_sync(self) -> None:
        self._bt_action("bt_sync")

    def _bt_connect(self) -> None:
        self._bt_action("bt_connect")

    def _bt_disconnect(self) -> None:
        self._bt_action("bt_disconnect")
