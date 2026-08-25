"""Hub Connexion — Wi-Fi, Bluetooth, USB."""
from __future__ import annotations

from PyQt6.QtWidgets import (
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


class ConnectionHubPanel(BaseAppPanel):
    APP_ID = "connection_hub"
    TITLE = "Connexion"
    DESCRIPTION = "Wi-Fi, Bluetooth, USB — connecter, analyser et appairer."
    ICON = "📶"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.tabs = QTabWidget()
        self.tabs.addTab(self._wifi_tab(), "📶 Wi-Fi")
        self.tabs.addTab(self._bt_tab(), "🔵 Bluetooth")
        self.tabs.addTab(self._usb_tab(), "🔌 USB / Caméras")
        self.body_layout.addWidget(self.tabs, 1)
        self.install_simple_result_area()

        auto_row = QHBoxLayout()
        auto_btn = QPushButton("⚡ Automatiser (scan + analyse)")
        auto_btn.setToolTip("Lancer le scan et l'analyse automatiques (Wi-Fi, Bluetooth, USB)")
        auto_btn.clicked.connect(self._auto_analyze)
        auto_row.addWidget(auto_btn)
        open_btn = QPushButton("Panneau réseau complet →")
        open_btn.setToolTip("Ouvrir le panneau réseau complet")
        open_btn.clicked.connect(lambda: self.open_app_requested.emit("network"))
        auto_row.addWidget(open_btn)
        self.body_layout.addLayout(auto_row)

    def set_sub_tab(self, detail: str) -> None:
        """Selectionne l'onglet interne (wifi/bt/usb) depuis la nav 2 niveaux."""
        idx = {"wifi": 0, "bt": 1, "usb": 2}.get(str(detail))
        if idx is not None and hasattr(self, "tabs"):
            self.tabs.setCurrentIndex(idx)

    def _wifi_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.wifi_list = QListWidget()
        lay.addWidget(self.wifi_list, 1)
        row = QHBoxLayout()
        for label, tool, kwargs, tip in (
            ("Scanner", "wifi_scan", {}, "Scanner les réseaux Wi-Fi disponibles"),
            ("Statut", "wifi_status", {}, "Voir le statut de la connexion Wi-Fi actuelle"),
            ("Connecter", "wifi_connect", {}, "Connecter au réseau Wi-Fi sélectionné"),
            ("Déconnecter", "wifi_disconnect", {}, "Déconnecter du réseau Wi-Fi actuel"),
        ):
            btn = QPushButton(label)
            btn.setToolTip(tip)
            if tool == "wifi_connect":
                btn.clicked.connect(self._wifi_connect)
            elif tool == "wifi_disconnect":
                btn.clicked.connect(lambda: self._run("wifi_disconnect"))
            else:
                btn.clicked.connect(lambda _, t=tool: self._run(t))
            row.addWidget(btn)
        lay.addLayout(row)
        analyze = QPushButton("Analyse avancée du réseau")
        analyze.setToolTip("Lancer un scan Wi-Fi + un rapport de statut complet")
        analyze.clicked.connect(self._wifi_analyze)
        lay.addWidget(analyze)
        return w

    def _bt_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.bt_list = QListWidget()
        lay.addWidget(self.bt_list, 1)
        row = QHBoxLayout()
        for label, tool, tip in (
            ("Scanner", "bt_scan", "Scanner les appareils Bluetooth disponibles"),
            ("Statut", "bt_status", "Voir le statut Bluetooth actuel"),
            ("Appairer", "bt_pair", "Appairer un nouvel appareil Bluetooth"),
            ("Connecter", "bt_connect", "Connecter à un appareil Bluetooth appairé"),
            ("Déconnecter", "bt_disconnect", "Déconnecter de l'appareil Bluetooth"),
        ):
            btn = QPushButton(label)
            btn.setToolTip(tip)
            if tool == "bt_pair":
                btn.clicked.connect(self._bt_pair)
            elif tool == "bt_connect":
                btn.clicked.connect(self._bt_connect)
            else:
                btn.clicked.connect(lambda _, t=tool: self._run(t, list_widget=self.bt_list))
            row.addWidget(btn)
        lay.addLayout(row)
        force = QPushButton("Appairage assisté (forcé)")
        force.setToolTip("Tente l'appairage automatique sur l'appareil sélectionné")
        force.clicked.connect(self._bt_force_pair)
        lay.addWidget(force)
        return w

    def _usb_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(
            QLabel(
                "USB — analyse des périphériques et reprogrammation de caméras WiFi "
                "(ex. modèles type Temu) pour appairage local."
            )
        )
        self.usb_list = QListWidget()
        lay.addWidget(self.usb_list, 1)
        row = QHBoxLayout()
        scan = QPushButton("Analyser USB")
        scan.setToolTip("Analyser les périphériques USB connectés")
        scan.clicked.connect(self._usb_scan)
        row.addWidget(scan)
        repro = QPushButton("Reprogrammer / Appairer caméra")
        repro.setToolTip("Reprogrammer une caméra USB/WiFi avec un firmware signé")
        repro.clicked.connect(self._usb_reprogram)
        row.addWidget(repro)
        lay.addLayout(row)
        return w

    def _run(self, tool: str, list_widget: QListWidget | None = None) -> None:
        res = self.call_tool(tool)
        lw = list_widget or self.wifi_list
        lw.clear()
        data = res.get("result") if res.get("ok") else res
        items = []
        if isinstance(data, dict):
            items = data.get("networks") or data.get("devices") or data.get("result") or []
            if isinstance(items, dict):
                items = list(items.values())
        if isinstance(items, list):
            for it in items:
                lw.addItem(str(it) if not isinstance(it, dict) else str(it.get("ssid") or it.get("name") or it))
        self.present_result(tool, res)

    def _wifi_connect(self) -> None:
        row = self.wifi_list.currentRow()
        ssid = self.wifi_list.currentItem().text() if row >= 0 else ""
        if not ssid:
            ssid, ok = QInputDialog.getText(self, "Wi-Fi", "SSID :")
            if not ok or not ssid.strip():
                return
            ssid = ssid.strip()
        pwd, ok = QInputDialog.getText(self, "Wi-Fi", f"Mot de passe pour {ssid} :")
        if not ok:
            return
        res = self.call_tool("wifi_connect", ssid=ssid, password=pwd or "")
        self.present_result("Connexion Wi-Fi", res)

    def _wifi_analyze(self) -> None:
        self._run("wifi_scan")
        self._run("wifi_status")
        self.set_status("Analyse Wi-Fi terminée — consultez la liste et le résultat.", True)

    def _bt_pair(self) -> None:
        addr, ok = QInputDialog.getText(self, "Bluetooth", "Adresse MAC de l'appareil :")
        if ok and addr.strip():
            res = self.call_tool("bt_pair", address=addr.strip())
            self.present_result("Appairage Bluetooth", res)

    def _bt_connect(self) -> None:
        addr, ok = QInputDialog.getText(self, "Bluetooth", "Adresse MAC :")
        if ok and addr.strip():
            res = self.call_tool("bt_connect", address=addr.strip())
            self.present_result("Connexion Bluetooth", res)

    def _bt_force_pair(self) -> None:
        self._run("bt_scan", list_widget=self.bt_list)
        res = self.call_tool("bt_sync")
        self.present_result("Appairage assisté", res)

    def _usb_scan(self) -> None:
        # KISS : delegue au ToolRegistry (outil 'scan' -> usb_watch.scan),
        # call_tool gere le fallback et l'erreur proprement.
        res = self.call_tool("scan")
        self.usb_list.clear()
        data = res.get("result") if res.get("ok") else res
        items = []
        if isinstance(data, dict):
            items = data.get("devices") or data.get("cameras") or []
        for dev in items:
            label = dev.get("name") if isinstance(dev, dict) else str(dev)
            self.usb_list.addItem(str(label))
        self.present_result("Scan USB", res)

    def _usb_reprogram(self) -> None:
        fw, ok = QInputDialog.getText(
            self,
            "Caméra USB/WiFi",
            "Nom du firmware signé (dossier Gaia/firmware) :",
        )
        if not ok or not fw.strip():
            return
        # Garde-fou : flash_firmware renvoie une erreur explicite (brick risk).
        res = self.call_tool("flash_firmware", camera_index=0, firmware=fw.strip())
        self.present_result("Reprogrammation caméra", res)

    def _auto_analyze(self) -> None:
        self._run("wifi_scan")
        self._run("bt_scan", list_widget=self.bt_list)
        self._usb_scan()
        self.set_status("Analyse automatique Wi-Fi + Bluetooth + USB terminée.", True)


def build_panel(parent=None) -> "ConnectionHubPanel":
    """Factory : construit le panneau Connexion (point d'entrée testable)."""
    return ConnectionHubPanel(parent)
