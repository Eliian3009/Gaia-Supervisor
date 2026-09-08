"""apps/system_panel/panel.py — V145 : panneau Système (observabilité 2 nœuds).

Affiche en temps réel (refresh manuel + au démarrage) :
  - État global (nominal / dégradé / critique) + latences des services clés.
  - Liste des services surveillés (health_dash) avec leur état.
  - Statut du nœud pair (Mini-PC 10.0.0.2) : online / down + âge du dernier
    heartbeat (critère V145 : coupure visible < 5 s dans l'UI).
"""
from __future__ import annotations

from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from apps.base import BaseAppPanel
from ui.color_constants import C_ACCENT, C_ERR, C_MUTED, C_OK


class SystemPanel(BaseAppPanel):
    """État santé local + nœud distant."""

    APP_ID = "system"
    TITLE = "Système"
    DESCRIPTION = "Observabilité locale : services, latences, nœud distant."
    ICON = "🖥"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    # ---------------------------------------------------------------- UI
    def _build_ui(self) -> None:
        self.global_label = QLabel("—")
        self.global_label.setObjectName("friendly_result")
        self.global_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body_layout.addWidget(self.global_label)

        self.local_card = self.add_body_card("🖥 Services locaux", QWidget())
        self.lat_card = self.add_body_card("⚡ Latences (ms)", QWidget())
        self.peer_card = self.add_body_card("🔗 Nœud distant", QWidget())

    def _fill(self, card, rows: list[tuple[str, str]]) -> None:
        """Remplit une carte avec des lignes label: valeur."""
        w = card.layout().itemAt(1).widget()  # body_host de add_body_card
        lay = w.layout()
        while lay.count():
            item = lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for label, value in rows:
            row = QHBoxLayout()
            l = QLabel(label)
            l.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
            v = QLabel(value)
            v.setStyleSheet(f"color:{C_ACCENT}; font-size:10px;")
            row.addWidget(l, 1)
            row.addWidget(v)
            lay.addLayout(row)

    # ------------------------------------------------------------- refresh
    def refresh(self) -> None:
        try:
            from core import observability as obs
            snap = obs.snapshot(include_peer=True)
        except Exception as exc:
            self.global_label.setText(f"⚠ observabilité indisponible : {exc}")
            return

        g = snap.get("global", "?")
        color = {"nominal": C_OK, "degrade": "#e5b95c", "critique": C_ERR}.get(g, C_MUTED)
        self.global_label.setStyleSheet(f"color:{color}; font-size:14px; font-weight:700;")
        self.global_label.setText(f"État global : {g.upper()}")

        # services locaux
        rows = []
        for s in snap.get("local", {}).get("systems", {}).items():
            name, info = s
            ok = bool(info.get("ok") or info.get("configured"))
            detail = info.get("note", f"{info.get('entries', info.get('devices', ''))}")
            rows.append((name, "✓" if ok else "✗" + (f" ({detail})" if detail else "")))
        self._fill(self.local_card, rows)

        # latences
        lat = snap.get("local", {}).get("latencies", {})
        self._fill(self.lat_card, [
            (k, f"{v:.0f}" if v >= 0 else "n/a") for k, v in lat.items()
        ])

        # nœud distant
        peer = snap.get("peer", {})
        state = peer.get("state", "down")
        pcolor = C_OK if state == "online" else C_ERR
        age = peer.get("last_seen_age_s")
        self._fill(self.peer_card, [
            ("état", f"{'🟢' if state == 'online' else '🔴'} {state}"),
            ("cible", peer.get("peer_target") or f"{peer.get('peer')}:{peer.get('port')}"),
            ("dernier heartbeat", f"{age}s" if age is not None else "—"),
            ("latence", f"{peer.get('latency_ms', 0):.0f} ms" if peer.get("latency_ms") else "—"),
        ])

        self.set_status(f"Observabilité OK — {g} · {len(rows)} services.", True)
