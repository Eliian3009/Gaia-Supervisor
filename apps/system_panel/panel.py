"""apps/system_panel/panel.py — V145 : panneau Système (observabilité 2 nœuds).

Affiche en temps réel (refresh manuel + au démarrage) :
  - État global (nominal / dégradé / critique) + latences des services clés.
  - Liste des services surveillés (health_dash) avec leur état.
  - Statut du nœud pair (Mini-PC 10.0.0.2) : online / down + âge du dernier
    heartbeat (critère V145 : coupure visible < 5 s dans l'UI).

Le probe HTTP du pair n'est jamais sur le thread UI (hang Windows
urlopen/socket.connect vers 10.0.0.2:8701).
"""
from __future__ import annotations

import threading
from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QWidget

from apps.base import BaseAppPanel
from ui.color_constants import C_ACCENT, C_ERR, C_MUTED, C_OK


class SystemPanel(BaseAppPanel):
    """État santé local + nœud distant."""

    APP_ID = "system"
    TITLE = "Système"
    DESCRIPTION = "Observabilité locale : services, latences, nœud distant."
    ICON = "🖥"

    peer_ready = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._local_ok = False
        self.peer_ready.connect(self._apply_peer)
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

    def _paint_global(self, g: str) -> None:
        color = {"nominal": C_OK, "degrade": "#e5b95c", "critique": C_ERR}.get(g, C_MUTED)
        self.global_label.setStyleSheet(f"color:{color}; font-size:14px; font-weight:700;")
        self.global_label.setText(f"État global : {g.upper()}")

    # ------------------------------------------------------------- refresh
    def refresh(self) -> None:
        """Local sync (thread UI) ; peer en arrière-plan (jamais de connect bloquant)."""
        try:
            from core import observability as obs
            snap = obs.snapshot(include_peer=False)
        except Exception as exc:
            self.global_label.setText(f"⚠ observabilité indisponible : {exc}")
            return

        self._apply_local(snap)
        self._merge_rust_telemetry()
        self._fill(self.peer_card, [
            ("état", "…"),
            ("cible", "…"),
            ("dernier heartbeat", "—"),
            ("latence", "—"),
        ])
        self._start_peer_probe()

    def _apply_local(self, snap: dict[str, Any]) -> None:
        self._local_ok = bool(snap.get("local", {}).get("ok", False))
        g = "critique" if not self._local_ok else "degrade"
        self._paint_global(g)

        rows = []
        for name, info in snap.get("local", {}).get("systems", {}).items():
            ok = bool(info.get("ok") or info.get("configured"))
            detail = info.get("note", f"{info.get('entries', info.get('devices', ''))}")
            rows.append((name, "✓" if ok else "✗" + (f" ({detail})" if detail else "")))
        self._fill(self.local_card, rows)

        lat = snap.get("local", {}).get("latencies", {})
        self._fill(self.lat_card, [
            (k, f"{v:.0f}" if isinstance(v, (int, float)) and v >= 0 else "n/a")
            for k, v in lat.items()
        ])
        self.set_status(f"Observabilité locale — {g} · {len(rows)} services.", True)

    def _merge_rust_telemetry(self) -> None:
        """Complète la carte locale avec la télémétrie Rust si la cdylib est là."""
        try:
            from modules.gaia_rust_bridge import system_telemetry

            rust = system_telemetry()
            tel = rust.get("telemetry") if rust.get("ok") else None
            if not isinstance(tel, dict):
                return
            extra = [
                ("rust backend", rust.get("backend", "rust")),
                ("CPU %", f"{tel.get('cpu_usage_percent', '—')}"),
                ("RAM", f"{tel.get('used_memory_mb', '—')}/{tel.get('total_memory_mb', '—')} Mo"),
                ("hôte", str(tel.get("host_name", "—"))),
            ]
            # Réaffiche la carte locale + lignes Rust (best-effort).
            w = self.local_card.layout().itemAt(1).widget()
            lay = w.layout()
            for label, value in extra:
                row = QHBoxLayout()
                l = QLabel(label)
                l.setStyleSheet(f"color:{C_MUTED}; font-size:10px;")
                v = QLabel(str(value))
                v.setStyleSheet(f"color:{C_ACCENT}; font-size:10px;")
                row.addWidget(l, 1)
                row.addWidget(v)
                lay.addLayout(row)
        except Exception:
            pass

    def _start_peer_probe(self) -> None:
        def _work() -> None:
            try:
                from core import observability as obs
                peer = obs.peer_status()
            except Exception as exc:
                peer = {"ok": False, "state": "down", "error": str(exc)[:120]}
            try:
                self.peer_ready.emit(peer)
            except RuntimeError:
                pass

        threading.Thread(target=_work, daemon=True, name="gaia-system-peer").start()

    def _apply_peer(self, peer: Any) -> None:
        if not isinstance(peer, dict):
            peer = {}
        state = peer.get("state", "down")
        age = peer.get("last_seen_age_s")
        self._fill(self.peer_card, [
            ("état", f"{'🟢' if state == 'online' else '🔴'} {state}"),
            ("cible", peer.get("peer_target") or f"{peer.get('peer')}:{peer.get('port')}"),
            ("dernier heartbeat", f"{age}s" if age is not None else "—"),
            ("latence", f"{peer.get('latency_ms', 0):.0f} ms" if peer.get("latency_ms") else "—"),
        ])
        if not self._local_ok:
            g = "critique"
        elif peer.get("ok"):
            g = "nominal"
        else:
            g = "degrade"
        self._paint_global(g)
        self.set_status(f"Observabilité OK — {g}.", True)
