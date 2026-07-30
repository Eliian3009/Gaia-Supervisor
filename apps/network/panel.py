"""apps/network/panel.py — App Réseau (Wi‑Fi + Bluetooth).

Fonctions attendues :
  Wi‑Fi : scanner, voir, connecter, déconnecter (+ force avec avertissement)
  BT    : scanner, appairer/sync, connecter, déconnecter (+ force + warning)
"""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPushButton, QTabWidget, QVBoxLayout, QWidget, QInputDialog,
)

from apps.base import BaseAppPanel


class NetworkPanel(BaseAppPanel):
    APP_ID = "network"
    APP_TITLE = "Réseau"
    APP_DESCRIPTION = "Wi‑Fi + Bluetooth — scan / connect / pair (SIM ou matériel)"
    APP_ICON = "🌐"

    def build_ui(self):
        self.tabs = QTabWidget()
        self.body_layout.addWidget(self.tabs)

        # ── WiFi ──
        wifi = QWidget()
        wl = QVBoxLayout(wifi)
        self.wifi_status = QLabel("État: …")
        self.wifi_status.setObjectName("muted")
        wl.addWidget(self.wifi_status)

        self.wifi_list = QListWidget()
        wl.addWidget(self.wifi_list, 1)

        row = QHBoxLayout()
        self.btn_wifi_scan = QPushButton("Scanner Wi‑Fi")
        self.btn_wifi_scan.clicked.connect(self._wifi_scan)
        self.btn_wifi_connect = QPushButton("Connecter")
        self.btn_wifi_connect.clicked.connect(self._wifi_connect)
        self.btn_wifi_disconnect = QPushButton("Déconnecter")
        self.btn_wifi_disconnect.clicked.connect(self._wifi_disconnect)
        self.wifi_force = QCheckBox("Forcer (avertissement)")
        row.addWidget(self.btn_wifi_scan)
        row.addWidget(self.btn_wifi_connect)
        row.addWidget(self.btn_wifi_disconnect)
        row.addWidget(self.wifi_force)
        row.addStretch()
        wl.addLayout(row)
        self.tabs.addTab(wifi, "Wi‑Fi")

        # ── Bluetooth ──
        bt = QWidget()
        bl = QVBoxLayout(bt)
        self.bt_status = QLabel("BT: …")
        self.bt_status.setObjectName("muted")
        bl.addWidget(self.bt_status)

        self.bt_list = QListWidget()
        bl.addWidget(self.bt_list, 1)

        brow = QHBoxLayout()
        self.btn_bt_scan = QPushButton("Scanner BT")
        self.btn_bt_scan.clicked.connect(self._bt_scan)
        self.btn_bt_pair = QPushButton("Appairer")
        self.btn_bt_pair.clicked.connect(self._bt_pair)
        self.btn_bt_sync = QPushButton("Sync")
        self.btn_bt_sync.clicked.connect(self._bt_sync)
        self.btn_bt_connect = QPushButton("Connecter")
        self.btn_bt_connect.clicked.connect(self._bt_connect)
        self.btn_bt_disconnect = QPushButton("Déconnecter")
        self.btn_bt_disconnect.clicked.connect(self._bt_disconnect)
        self.bt_force = QCheckBox("Forcer (avertissement)")
        for w in (self.btn_bt_scan, self.btn_bt_pair, self.btn_bt_sync,
                  self.btn_bt_connect, self.btn_bt_disconnect, self.bt_force):
            brow.addWidget(w)
        brow.addStretch()
        bl.addLayout(brow)
        self.tabs.addTab(bt, "Bluetooth")

        self.refresh()

    # ── helpers ──────────────────────────────────────────────────

    def _confirm_force(self, action: str) -> bool:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Forçage — avertissement")
        box.setText(
            f"Tu demandes un FORÇAGE pour : {action}\n\n"
            "Ceci contourne les garde-fous (SSID inconnu, mdp manquant, "
            "appareil non découvert…). Trust=0 : action manuelle uniquement.\n\n"
            "Continuer ?"
        )
        box.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return box.exec() == QMessageBox.StandardButton.Yes

    def _selected_wifi_ssid(self) -> str | None:
        item = self.wifi_list.currentItem()
        if not item:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def _selected_bt_addr(self) -> str | None:
        item = self.bt_list.currentItem()
        if not item:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def _call_net(self, mod_name: str, fn_name: str, **kwargs):
        import importlib
        mod = importlib.import_module(mod_name)
        return getattr(mod, fn_name)(**kwargs)

    # ── WiFi ─────────────────────────────────────────────────────

    def refresh(self):
        try:
            st = self._call_net("network_devices", "wifi_status")
            if st.get("ok"):
                ssid = st.get("ssid") or "—"
                state = st.get("state") or ("connected" if st.get("connected") else "disconnected")
                backend = st.get("backend", "?")
                self.wifi_status.setText(
                    f"Wi‑Fi: {state} | SSID={ssid} | signal={st.get('signal')} | backend={backend}")
            else:
                self.wifi_status.setText(f"Wi‑Fi erreur: {st.get('error')}")
            bst = self._call_net("bluetooth_devices", "bt_status")
            if bst.get("ok"):
                self.bt_status.setText(
                    f"BT powered={bst.get('powered')} | connected={bst.get('connected')} | "
                    f"paired={bst.get('paired_count')} | backend={bst.get('backend')}")
            self.set_status("Réseau prêt")
        except Exception as e:
            self.set_status(str(e), error=True)

    def _wifi_scan(self):
        r = self._call_net("network_devices", "wifi_scan")
        self.wifi_list.clear()
        if not self.show_result(r, f"Scan: {r.get('count', 0)} réseaux"):
            return
        for n in r.get("networks") or []:
            ssid = n.get("ssid", "?")
            label = f"{ssid}  ·  {n.get('signal', 0)}%  ·  {n.get('security') or n.get('auth', '')}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, ssid)
            self.wifi_list.addItem(item)
        self.refresh()

    def _wifi_connect(self):
        ssid = self._selected_wifi_ssid()
        if not ssid:
            self.set_status("Sélectionne un réseau", error=True)
            return
        force = self.wifi_force.isChecked()
        confirmed = False
        if force:
            if not self._confirm_force(f"wifi_connect {ssid}"):
                self.set_status("Forçage annulé")
                return
            confirmed = True
        password = None
        # demande mdp si réseau sécurisé (sauf force)
        pwd, ok = QInputDialog.getText(
            self, "Mot de passe Wi‑Fi",
            f"Mot de passe pour « {ssid} » (vide si Open / force) :",
            QLineEdit.EchoMode.Password,
        )
        if ok:
            password = pwd or None
        r = self._call_net(
            "network_devices", "wifi_connect",
            ssid=ssid, password=password, force=force, confirmed=confirmed,
        )
        if r.get("needs_confirm"):
            self.set_status(r.get("warning") or "confirmation requise", error=True)
            return
        warn = r.get("warning")
        msg = f"Connecté à {ssid}" + (f" ⚠ {warn[:80]}" if warn else "")
        self.show_result(r, msg)
        self.refresh()

    def _wifi_disconnect(self):
        force = self.wifi_force.isChecked()
        confirmed = False
        if force:
            if not self._confirm_force("wifi_disconnect"):
                self.set_status("Forçage annulé")
                return
            confirmed = True
        r = self._call_net(
            "network_devices", "wifi_disconnect",
            force=force, confirmed=confirmed,
        )
        self.show_result(r, "Déconnecté")
        self.refresh()

    # ── Bluetooth ────────────────────────────────────────────────

    def _bt_scan(self):
        r = self._call_net("bluetooth_devices", "bt_scan")
        self.bt_list.clear()
        if not self.show_result(r, f"BT scan: {r.get('count', 0)} appareils"):
            return
        for d in r.get("devices") or []:
            flags = []
            if d.get("paired"):
                flags.append("paired")
            if d.get("connected"):
                flags.append("connected")
            if d.get("sync_supported"):
                flags.append("sync")
            label = (f"{d.get('name', '?')}  ·  {d.get('addr')}  ·  "
                     f"{d.get('type', '')}  ·  {','.join(flags) or 'new'}")
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, d.get("addr"))
            self.bt_list.addItem(item)
        self.refresh()

    def _bt_action(self, fn: str, need_addr: bool = True):
        addr = self._selected_bt_addr() if need_addr else None
        if need_addr and not addr:
            self.set_status("Sélectionne un appareil BT", error=True)
            return
        force = self.bt_force.isChecked()
        confirmed = False
        if force:
            if not self._confirm_force(f"{fn} {addr or ''}"):
                self.set_status("Forçage annulé")
                return
            confirmed = True
        kwargs = {"force": force, "confirmed": confirmed}
        if need_addr:
            kwargs["addr"] = addr
        r = self._call_net("bluetooth_devices", fn, **kwargs)
        if r.get("needs_confirm"):
            self.set_status(r.get("warning") or "confirmation requise", error=True)
            return
        warn = r.get("warning")
        self.show_result(r, f"{fn} OK" + (f" ⚠ {warn[:60]}" if warn else ""))
        self._bt_scan()

    def _bt_pair(self):
        self._bt_action("bt_pair")

    def _bt_sync(self):
        self._bt_action("bt_sync")

    def _bt_connect(self):
        self._bt_action("bt_connect")

    def _bt_disconnect(self):
        # disconnect peut cibler la sélection ou le connected courant
        addr = self._selected_bt_addr()
        force = self.bt_force.isChecked()
        confirmed = False
        if force:
            if not self._confirm_force("bt_disconnect"):
                return
            confirmed = True
        kwargs = {"force": force, "confirmed": confirmed}
        if addr:
            kwargs["addr"] = addr
        r = self._call_net("bluetooth_devices", "bt_disconnect", **kwargs)
        self.show_result(r, "BT déconnecté")
        self._bt_scan()
