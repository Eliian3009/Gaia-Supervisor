"""ui/status_column_handlers.py — Gestionnaires d'état pour StatusColumn."""
from __future__ import annotations

from ui.color_constants import C_OK, C_ERR, C_WARN, C_MUTED
from ui.card_styles import chip_badge_style


class StatusColumnHandlers:
    """Gestionnaires pour mettre à jour l'état des cartes."""

    def __init__(self, parent):
        self._parent = parent

    def apply_autopilot(self, on: bool) -> None:
        if on:
            self._parent._auto_chip.setText("Autopilot · ON")
            self._parent._auto_chip.setStyleSheet(chip_badge_style(on=True))
        else:
            self._parent._auto_chip.setText("Autopilot · OFF")
            self._parent._auto_chip.setStyleSheet(chip_badge_style())

    def apply_monitoring(self, health: dict) -> None:
        ok = health.get("ok", False)
        mesh = health.get("mesh_nodes", 0)
        status_text = "OK" if ok else "Down"
        status_color = C_OK if ok else C_ERR
        self._parent._mon_status_lbl.setText(f"État : {status_text}")
        self._parent._mon_status_lbl.setStyleSheet(f"color:{status_color}; font-size:10px; font-weight:600;")
        mesh_color = C_OK if mesh >= 2 else (C_WARN if mesh >= 1 else C_ERR)
        self._parent._mon_mesh_lbl.setText(f"Mesh : {mesh}/2 nodes")
        self._parent._mon_mesh_lbl.setStyleSheet(f"color:{mesh_color}; font-size:10px;")
        self._parent._card_mon.set_status("ok" if ok and mesh >= 1 else "warn")

    def apply_resources(self, data: dict) -> None:
        self._parent._cpu_row.set_value(data.get("cpu"))
        self._parent._ram_row.set_value(data.get("ram"))
        gpu = data.get("gpu")
        self._parent._gpu_row.set_value(gpu, extra="N/A" if gpu is None else "")
        disk = data.get("disk_text", "—")
        self._parent._disk_lbl.setText(f"💾 {disk}")
        worst = max(
            (x for x in (data.get("cpu"), data.get("ram"), data.get("gpu")) if x is not None),
            default=0,
        )
        if worst >= 85:
            self._parent._card_res.set_status("warn")
        elif data.get("cpu") is not None or data.get("ram") is not None:
            self._parent._card_res.set_status("ok")
        else:
            self._parent._card_res.set_status("idle")

    def apply_nodes(self, text: str) -> None:
        self._parent._card_nodes.set_summary(text)
        if "en ligne" in text and "hors ligne" not in text.split("\n")[0]:
            self._parent._card_nodes.set_status("ok")
        elif "en ligne" in text:
            self._parent._card_nodes.set_status("warn")
        else:
            self._parent._card_nodes.set_status("err")

    def apply_network(self, text: str) -> None:
        self._parent._card_net.set_summary(text)
        low = text.lower()
        if "connecté" in low or "connecte" in low:
            self._parent._card_net.set_status("ok")
        elif "non connecté" in low or "sim" in low:
            self._parent._card_net.set_status("warn")
        else:
            self._parent._card_net.set_status("idle")

    def apply_devices(self, text: str) -> None:
        self._parent._card_dev.set_summary(text)
        if "✓" in text or "détectée" in text.lower():
            self._parent._card_dev.set_status("ok")
        elif "aucune" in text.lower() or "erreur" in text.lower():
            self._parent._card_dev.set_status("warn")
        else:
            self._parent._card_dev.set_status("idle")

    def apply_usb(self, text: str) -> None:
        self._parent._card_usb.set_summary(text)
        self._parent._card_usb.set_status("ok" if "PnP" in text else "idle")

    def apply_mail(self, text: str) -> None:
        self._parent._card_mail.set_summary(text)
        if "non connecté" in text.lower() or "non connecte" in text.lower():
            self._parent._card_mail.set_status("idle")
        elif "🔴" in text:
            self._parent._card_mail.set_status("warn")
        else:
            self._parent._card_mail.set_status("ok")
