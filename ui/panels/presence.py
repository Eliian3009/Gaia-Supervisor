"""ui/panels/presence.py — PresencePanel : suivi présence (M7).

Migré depuis gaia_opal_panels.py. Le serveur n'expose QU'UN endpoint présence :
GET /api/presence (journal d'événements enter/leave écrit par daily_agent).
Le panel poll cet endpoint (auto + bouton Actualiser) et affiche l'état
courant (LED) + le journal. Aucun bouton mort : les anciens boutons
start/stop/test_ntfy (endpoints inexistants) ont été retirés.
URLs serveur via gaia_common.cfg (pas de port en dur).
"""
from datetime import datetime

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit
)
from PyQt6.QtCore import Qt, QTimer

from ui.themes import get_t
from ui.panels.base import PanelBase
import gaia_common as gc


def _server_base():
    host = gc.cfg("server_host", "127.0.0.1")
    port = gc.cfg("server_port", 8001)
    return f"http://{host}:{port}"


class PresencePanel(PanelBase):
    """Panneau présence : journal des événements enter/leave + état courant."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("presence")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.title = QLabel("👁  Présence Proactive (M7)")
        layout.addWidget(self.title)

        # Status
        self.status_card = QFrame()
        self.status_card.setFixedHeight(80)
        self.status_card.setToolTip("État courant : PRÉSENT si le dernier événement est une entrée")
        sc_layout = QHBoxLayout(self.status_card)
        self.led = QLabel("●")
        sc_layout.addWidget(self.led, alignment=Qt.AlignmentFlag.AlignCenter)
        self.status_text = QLabel("EN ATTENTE\nChargement du journal présence...")
        self.status_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sc_layout.addWidget(self.status_text, 1)
        layout.addWidget(self.status_card)

        # Contrôles
        ctrl = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 ACTUALISER")
        self.btn_refresh.setObjectName("primary")
        self.btn_refresh.setToolTip("Relit le journal présence depuis le serveur")
        self.btn_auto = QPushButton("⏱ AUTO (3 s)")
        self.btn_auto.setToolTip("Active/désactive l'actualisation automatique")
        self.btn_auto.setCheckable(True)
        self.btn_auto.setChecked(True)
        ctrl.addWidget(self.btn_refresh)
        ctrl.addWidget(self.btn_auto)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        # Log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(QLabel("📋 Journal présence :"))
        layout.addWidget(self.log, 1)

        # Connexions
        self.btn_refresh.clicked.connect(self.poll_presence)
        self.btn_auto.toggled.connect(self._toggle_auto)

        self._apply_styles()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.poll_presence)
        self._timer.start(3000)
        self.poll_presence()

    def _apply_styles(self):
        t = get_t()
        self.title.setStyleSheet(f"font-size:14px; font-weight:600; color:{t['accent']};")
        self.status_card.setStyleSheet(f"""
            QFrame {{ background:{t['panel']}; border:2px solid {t['line']}; border-radius:10px; }}
        """)
        self.status_text.setStyleSheet(f"font-size:14px; color:{t['ink']};")
        self.led.setStyleSheet(f"font-size:32px; color:{t['dim']};")
        self.log.setStyleSheet(f"""
            QTextEdit {{ background:{t['panel2']}; color:{t['ink']};
                border:1px solid {t['line']}; border-radius:6px; padding:8px;
                font-family:'Consolas',monospace; font-size:11px; }}
        """)

    def refresh_theme(self):
        self._apply_styles()

    def _toggle_auto(self, on):
        if on:
            self._timer.start(3000)
            self.status_card.setToolTip("Actualisation automatique activée (3 s)")
        else:
            self._timer.stop()
            self.status_card.setToolTip("Actualisation automatique désactivée")

    def poll_presence(self):
        """Lit GET /api/presence (journal enter/leave) — thread non-bloquant."""
        self.btn_refresh.setEnabled(False)
        def _do():
            try:
                import requests
                r = requests.get(f"{_server_base()}/api/presence?limit=30", timeout=5)
                if r.status_code == 200:
                    events = r.json().get("events", []) or []
                else:
                    events = []
            except Exception:
                events = None
            QTimer.singleShot(0, lambda: self._render(events))
        import threading
        threading.Thread(target=_do, daemon=True).start()

    def _render(self, events):
        self.btn_refresh.setEnabled(True)
        t = get_t()
        if events is None:
            self.led.setStyleSheet(f"font-size:32px; color:{t['dim']};")
            self.status_text.setText("SERVEUR INJOIGNABLE\nVérifiez que le serveur tourne")
            self.log.setPlainText("⚠️ Impossible de joindre le serveur Gaia.")
            return
        if not events:
            self.led.setStyleSheet(f"font-size:32px; color:{t['dim']};")
            self.status_text.setText("AUCUN ÉVÉNEMENT\nLe journal présence est vide")
            self.log.setPlainText("(aucun événement enregistré)")
            return
        # État courant = dernier événement
        last = events[-1]
        present = last.get("event") in ("enter", "entree", "present")
        color = t['green'] if present else t['red']
        name = last.get("name", "inconnu")
        when = last.get("iso", "")
        try:
            when = datetime.fromisoformat(when).strftime("%H:%M:%S") if when else ""
        except Exception:
            when = ""
        self.led.setStyleSheet(f"font-size:32px; color:{color};")
        self.status_text.setText(
            f"{'PRÉSENT' if present else 'ABSENT'}\n{name} — {when}")
        # Journal (du plus récent au plus ancien)
        lines = []
        for ev in reversed(events):
            ev_name = ev.get("name", "?")
            ev_event = ev.get("event", "?")
            ev_when = ev.get("iso", "")[11:19] if ev.get("iso") else ""
            picto = "🟢 entrée" if ev_event in ("enter", "entree") else \
                    ("🔴 sortie" if ev_event in ("leave", "sortie") else f"• {ev_event}")
            lines.append(f"{ev_when}  {ev_name:<12} {picto}")
        self.log.setPlainText("\n".join(lines))

    def closeEvent(self, ev):
        self._timer.stop()
        super().closeEvent(ev)
