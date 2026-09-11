"""ui/connection_status_bar.py - Pastilles live Wi-Fi / Bluetooth / USB.

Affiche sous le logo Ga-ia un etat de connexion en temps reel, rafraichi
periodiquement (timer). Interroge les vrais backends Windows (netsh /
powershell / usb_watch) via les modules du projet, avec fallbacks surs
(Trust=0, jamais de crash). USB : deduplique par VID/PID (une seule WebCam
physique peut apparaitre 3 fois sous Windows).

C'est la pastille "Connexion" de la barre de statut live demandee par sangoku.
"""
from __future__ import annotations

import os

from PyQt6.QtCore import QTimer, Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget

from ui.pill_metrics import CHROME_ROW_MARGINS, TAB_SPACING, apply_row_layout
from ui.ui_typography import chrome_font


def _safe(mod_name: str, fn_name: str):
    """Importe un module reseau/bt/usb en fallback sur et retourne le call."""
    import importlib
    try:
        mod = importlib.import_module(mod_name)
    except Exception:
        try:
            mod = importlib.import_module(f"modules.{mod_name}")
        except Exception:
            return None
    return getattr(mod, fn_name, None)


def _dedup_usb_cameras(devices):
    """Une WebCam physique = 1 entree. Windows en expose souvent 3
    (UVC / Studio Effects / UAC) avec meme VID/PID. On deduplique."""
    seen = set()
    real = []
    for d in devices or []:
        if not isinstance(d, dict):
            real.append(d)
            continue
        vid = (d.get("vendor_id") or d.get("vid") or "").upper()
        pid = (d.get("product_id") or d.get("pid") or "").upper()
        key = (vid, pid)
        if key and key != ("", ""):
            if key in seen:
                continue
            seen.add(key)
        real.append(d)
    return real


class ConnectionStatusBar(QFrame):
    """Rangée de 3 pastilles live : Wi-Fi / Bluetooth / USB."""

    connection_requested = pyqtSignal(str)  # "wifi" | "bluetooth" | "usb"

    def __init__(self, parent=None, refresh_ms: int = 3000):
        super().__init__(parent)
        self.setObjectName("connection_status_bar")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(*CHROME_ROW_MARGINS)
        lay.setSpacing(TAB_SPACING)
        apply_row_layout(self)

        self._wifi = self._pill("📶", "Wi-Fi")
        self._bt = self._pill("🔵", "BT")
        self._usb = self._pill("🔌", "USB")
        for w in (self._wifi, self._bt, self._usb):
            lay.addWidget(w)
        lay.addStretch(1)

        self._timer = QTimer(self)
        self._timer.setInterval(refresh_ms)
        self._timer.timeout.connect(self.refresh)
        self.refresh()

    def _pill(self, icon: str, label: str) -> QLabel:
        lbl = QLabel(f"{icon} {label} · …")
        lbl.setObjectName("conn_pill")
        lbl.setFont(chrome_font(10))
        lbl.setCursor(Qt.CursorShape.PointingHandCursor)
        lbl.setToolTip(f"Statut {label} (cliquez pour ouvrir Connexion)")
        lbl.mousePressEvent = lambda e, l=label: self._on_click(l)
        return lbl

    def _on_click(self, label: str) -> None:
        key = {"Wi-Fi": "wifi", "BT": "bluetooth", "USB": "usb"}.get(label)
        if key:
            self.connection_requested.emit(key)

    def _set(self, pill: QLabel, text: str, ok: bool) -> None:
        pill.setText(text)
        pill.setProperty("state", "ok" if ok else "off")
        pill.style().unpolish(pill)
        pill.style().polish(pill)

    def refresh(self) -> None:
        if os.environ.get("GAIA_TEST_MODE") == "1" or os.environ.get("GAIA_SIM") == "1":
            self._set(self._wifi, "📶 Wi-Fi · sim", False)
            self._set(self._bt, "🔵 BT · sim", False)
            self._set(self._usb, "🔌 USB · sim", False)
            return
        fn = _safe("network_devices", "wifi_status")
        if fn:
            try:
                st = fn()
                if isinstance(st, dict):
                    data = st.get("result") if isinstance(st.get("result"), dict) else st
                    connected = data.get("connected")
                    ssid = data.get("ssid")
                    if connected and ssid:
                        self._set(self._wifi, f"📶 Wi-Fi · {ssid}", True)
                    elif st.get("ok") or data.get("backend"):
                        self._set(self._wifi, f"📶 Wi-Fi · {data.get('backend','local')}", False)
                    else:
                        self._set(self._wifi, f"📶 Wi-Fi · {str(st.get('error','—'))[:24]}", False)
                else:
                    self._set(self._wifi, "📶 Wi-Fi · ?", False)
            except Exception as e:
                self._set(self._wifi, f"📶 Wi-Fi · err", False)
        else:
            self._set(self._wifi, "📶 Wi-Fi · n/d", False)

        # Bluetooth
        fn = _safe("bluetooth_devices", "bt_status")
        if fn:
            try:
                bt = fn()
                if isinstance(bt, dict):
                    data = bt.get("result") if isinstance(bt.get("result"), dict) else bt
                    devs = data.get("connected_devices") or []
                    if devs:
                        self._set(self._bt, f"🔵 BT · {len(devs)}", True)
                    elif bt.get("ok"):
                        self._set(self._bt, "🔵 BT · pret", False)
                    else:
                        self._set(self._bt, f"🔵 BT · {str(bt.get('error','—'))[:20]}", False)
                else:
                    self._set(self._bt, "🔵 BT · ?", False)
            except Exception:
                self._set(self._bt, "🔵 BT · err", False)
        else:
            self._set(self._bt, "🔵 BT · n/d", False)

        # USB (dedup cameras)
        fn = _safe("usb_watch", "scan")
        if fn:
            try:
                us = fn()
                if isinstance(us, dict):
                    cams = us.get("cameras_pnp") or us.get("cameras") or []
                    cams = _dedup_usb_cameras(cams)
                    n = len(cams)
                    self._set(self._usb, f"🔌 USB · {n} cam", n > 0)
                else:
                    self._set(self._usb, "🔌 USB · ?", False)
            except Exception:
                self._set(self._usb, "🔌 USB · err", False)
        else:
            self._set(self._usb, "🔌 USB · n/d", False)

    def start(self) -> None:
        if os.environ.get("GAIA_TEST_MODE") == "1":
            return
        self._timer.start()

    def stop(self) -> None:
        self._timer.stop()
