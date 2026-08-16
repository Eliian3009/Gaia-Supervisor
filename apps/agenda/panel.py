"""Agenda — calendrier mensuel classique + sync Google Calendar."""
from __future__ import annotations

from datetime import date

from PyQt6.QtCore import QByteArray, QTimer, Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from apps.agenda.calendar_widget import CalendarGridWidget
from apps.agenda.event_dialog import EventDialog
from apps.base import BaseAppPanel


MONTH_NAMES = [
    "",
    "Janvier",
    "Février",
    "Mars",
    "Avril",
    "Mai",
    "Juin",
    "Juillet",
    "Août",
    "Septembre",
    "Octobre",
    "Novembre",
    "Décembre",
]


class AgendaPanel(BaseAppPanel):
    APP_ID = "agenda"
    TITLE = "Calendrier"
    DESCRIPTION = "Calendrier mensuel — événements locaux et synchronisation Google Calendar (Gmail)."
    ICON = "📅"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._selected_date = date.today()
        self._events: list[dict] = []
        self._oauth_state: str | None = None
        self._oauth_timer = QTimer(self)
        self._oauth_timer.timeout.connect(self._oauth_poll_tick)
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        nav = QHBoxLayout()
        self.prev_btn = QPushButton("◀")
        self.prev_btn.setFixedWidth(36)
        self.prev_btn.setToolTip("Afficher le mois précédent")
        self.prev_btn.clicked.connect(self._prev_month)
        nav.addWidget(self.prev_btn)

        self.month_label = QLabel()
        self.month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.month_label.setStyleSheet("font-size: 16px; font-weight: 600;")
        nav.addWidget(self.month_label, 1)

        self.today_btn = QPushButton("Aujourd'hui")
        self.today_btn.setToolTip("Revenir au mois et à la date du jour")
        self.today_btn.clicked.connect(self._go_today)
        nav.addWidget(self.today_btn)

        self.next_btn = QPushButton("▶")
        self.next_btn.setFixedWidth(36)
        self.next_btn.setToolTip("Afficher le mois suivant")
        self.next_btn.clicked.connect(self._next_month)
        nav.addWidget(self.next_btn)
        self.body_layout.addLayout(nav)

        content = QHBoxLayout()
        self.calendar = CalendarGridWidget()
        self.calendar.setMinimumHeight(360)
        self.calendar.day_selected.connect(self._on_day_selected)
        self.calendar.day_activated.connect(self._add_event_for_date)
        content.addWidget(self.calendar, 3)

        side = QVBoxLayout()
        self.day_label = QLabel()
        self.day_label.setStyleSheet("font-weight: 600;")
        side.addWidget(self.day_label)

        self.events_list = QListWidget()
        self.events_list.itemDoubleClicked.connect(self._edit_selected_event)
        side.addWidget(self.events_list, 1)

        side_btns = QHBoxLayout()
        add_btn = QPushButton("➕ Ajouter")
        add_btn.setToolTip("Ajouter un événement à la date sélectionnée")
        add_btn.clicked.connect(lambda: self._add_event_for_date(self._selected_date))
        side_btns.addWidget(add_btn)
        edit_btn = QPushButton("✏ Modifier")
        edit_btn.setToolTip("Modifier l'événement sélectionné")
        edit_btn.clicked.connect(self._edit_selected_event)
        side_btns.addWidget(edit_btn)
        del_btn = QPushButton("🗑")
        del_btn.setToolTip("Supprimer l'événement sélectionné")
        del_btn.clicked.connect(self._delete_selected_event)
        side_btns.addWidget(del_btn)
        side.addLayout(side_btns)

        side_wrap = QWidget()
        side_wrap.setLayout(side)
        content.addWidget(side_wrap, 1)
        self.body_layout.addLayout(content, 1)

        google_block = QWidget()
        google_lay = QVBoxLayout(google_block)
        google_lay.setContentsMargins(0, 0, 0, 0)
        sync_row = QHBoxLayout()
        pull_btn = QPushButton("⬇ Google")
        pull_btn.setToolTip("Télécharger les événements Google Calendar")
        pull_btn.clicked.connect(self._sync_pull)
        sync_row.addWidget(pull_btn)
        push_btn = QPushButton("⬆ Google")
        push_btn.setToolTip("Envoyer les événements locaux vers Google")
        push_btn.clicked.connect(self._sync_push)
        sync_row.addWidget(push_btn)
        google_lay.addLayout(sync_row)
        google_row = QHBoxLayout()
        self.google_status = QLabel("Google : …")
        self.google_status.setStyleSheet("font-size: 11px; color: #888;")
        google_row.addWidget(self.google_status, 1)
        self.google_connect_btn = QPushButton("Connecter")
        self.google_connect_btn.setToolTip("Connecter ou révoquer l'accès Google Calendar")
        self.google_connect_btn.clicked.connect(self._google_connect)
        google_row.addWidget(self.google_connect_btn)
        google_lay.addLayout(google_row)
        self.oauth_qr = QLabel()
        self.oauth_qr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.oauth_qr.setMaximumHeight(140)
        google_lay.addWidget(self.oauth_qr)
        self.add_expert_section(google_block, "Synchronisation Google Calendar")

        self.set_status(
            "Double-cliquez un jour pour ajouter un événement.",
            True,
        )

    def _update_month_label(self) -> None:
        table = self.calendar.month_table()
        if table:
            self.month_label.setText(table.title)
        else:
            y, m = self.calendar.current_year_month()
            self.month_label.setText(f"{MONTH_NAMES[m]} {y}")

    def _on_day_selected(self, d: date) -> None:
        self._selected_date = d
        self._refresh_day_events()

    def _refresh_day_events(self) -> None:
        d = self._selected_date
        self.day_label.setText(d.strftime("%A %d %B %Y").capitalize())
        res = self.call_tool("calendar_list", year=d.year, month=d.month, day=d.day)
        self._events = []
        if res.get("ok"):
            payload = res.get("result") if isinstance(res.get("result"), dict) else res
            self._events = payload.get("events", []) if isinstance(payload, dict) else []
        self.events_list.clear()
        for ev in self._events:
            src = "G" if ev.get("google_id") else "L"
            self.events_list.addItem(
                f"[{src}] {ev.get('start_time', '')}–{ev.get('end_time', '')}  {ev.get('title', '')}"
            )

    def _prev_month(self) -> None:
        y, m = self.calendar.current_year_month()
        if m == 1:
            y, m = y - 1, 12
        else:
            m -= 1
        self.calendar.refresh_month(y, m)
        self._update_month_label()

    def _next_month(self) -> None:
        y, m = self.calendar.current_year_month()
        if m == 12:
            y, m = y + 1, 1
        else:
            m += 1
        self.calendar.refresh_month(y, m)
        self._update_month_label()

    def _go_today(self) -> None:
        today = date.today()
        self.calendar.refresh_month(today.year, today.month)
        self.calendar.set_selected_date(today)
        self._selected_date = today
        self._update_month_label()
        self._refresh_day_events()

    def refresh(self) -> None:
        y, m = self.calendar.current_year_month()
        self.calendar.refresh_month(y, m)
        self._update_month_label()
        self._refresh_day_events()
        self._refresh_google_status()

    def _selected_event(self) -> dict | None:
        row = self.events_list.currentRow()
        if row < 0 or row >= len(self._events):
            return None
        return self._events[row]

    def _add_event_for_date(self, d: date) -> None:
        dlg = EventDialog(self, default_date=d)
        if dlg.exec() != dlg.DialogCode.Accepted or dlg.was_deleted():
            return
        payload = dlg.payload()
        if not payload["title"]:
            self.set_status("Titre requis.", False)
            return
        res = self.call_tool(
            "calendar_add",
            title=payload["title"],
            event_date=payload["date"],
            start_time=payload["start_time"],
            end_time=payload["end_time"],
            description=payload["description"],
            location=payload["location"],
            push_google=True,
        )
        self.present_result("Événement ajouté", res)
        self.refresh()

    def _edit_selected_event(self) -> None:
        ev = self._selected_event()
        if not ev:
            self.set_status("Sélectionnez un événement.", False)
            return
        dlg = EventDialog(self, event=ev)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        if dlg.was_deleted():
            res = self.call_tool("calendar_delete", event_id=ev["id"], remove_google=True)
            self.present_result("Événement supprimé", res)
        else:
            payload = dlg.payload()
            if not payload["title"]:
                self.set_status("Titre requis.", False)
                return
            res = self.call_tool("calendar_update", event_id=ev["id"], **payload)
            push = self.call_tool("calendar_push_event", event_id=ev["id"])
            if not push.get("ok"):
                res = {**res, "google_warning": push.get("error")}
            self.present_result("Événement modifié", res)
        self.refresh()

    def _delete_selected_event(self) -> None:
        ev = self._selected_event()
        if not ev:
            self.set_status("Sélectionnez un événement.", False)
            return
        if (
            QMessageBox.question(
                self,
                "Supprimer",
                f"Supprimer « {ev.get('title', '')} » ?",
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        res = self.call_tool("calendar_delete", event_id=ev["id"], remove_google=True)
        self.present_result("Événement supprimé", res)
        self.refresh()

    def _sync_pull(self) -> None:
        y, m = self.calendar.current_year_month()
        res = self.call_tool("calendar_sync_pull", year=y, month=m)
        self.present_result("Synchronisation Google (téléchargement)", res)
        self.refresh()

    def _sync_push(self) -> None:
        res = self.call_tool("calendar_sync_push")
        self.present_result("Synchronisation Google (envoi)", res)
        self.refresh()

    def _refresh_google_status(self) -> None:
        try:
            from oauth_qr import has_token, status as oauth_status
        except Exception:
            self.google_status.setText("Google : module OAuth indisponible")
            return
        connected = has_token("google")
        st = oauth_status()
        prov_val = st.get("providers") or {}
        if isinstance(prov_val, list):
            prov_dict = {p: {} for p in prov_val}
        else:
            prov_dict = prov_val
        g = prov_dict.get("google", {})
        if connected:
            self.google_status.setText("Google : connecté ✓")
            self.google_connect_btn.setText("Révoquer")
        else:
            cfg = "configuré" if g.get("configured") else "non configuré"
            self.google_status.setText(f"Google : non connecté ({cfg})")
            self.google_connect_btn.setText("Connecter")

    def _google_connect(self) -> None:
        try:
            from oauth_qr import has_token, oauth_ui_enabled, revoke, start
        except Exception as exc:
            self.set_status(f"OAuth : {exc}", False)
            return
        if has_token("google"):
            if (
                QMessageBox.question(self, "Révoquer", "Supprimer le token Google local ?")
                != QMessageBox.StandardButton.Yes
            ):
                return
            revoke("google")
            self._oauth_timer.stop()
            self._oauth_state = None
            self.oauth_qr.clear()
            self._refresh_google_status()
            return
        if not oauth_ui_enabled():
            self.set_status("OAuth UI désactivé — GAIA_OAUTH_UI=1 requis.", False)
            return
        res = start("google")
        if not res.get("ok"):
            self.set_status(res.get("error", "Échec OAuth"), False)
            return
        self._oauth_state = res.get("state")
        qr = res.get("qr") or ""
        if qr.startswith("data:image"):
            import base64

            raw = qr.split(",", 1)[-1]
            pix = QPixmap()
            pix.loadFromData(QByteArray(base64.b64decode(raw)))
            self.oauth_qr.setPixmap(pix.scaledToWidth(128, Qt.TransformationMode.SmoothTransformation))
        self.set_status("Scannez le QR avec votre téléphone pour autoriser Google.", True)
        self._oauth_timer.start(4000)

    def _oauth_poll_tick(self) -> None:
        if not self._oauth_state:
            return
        try:
            from oauth_qr import poll
        except Exception:
            self._oauth_timer.stop()
            return
        res = poll(self._oauth_state)
        if res.get("ok"):
            self._oauth_timer.stop()
            self._oauth_state = None
            self.oauth_qr.clear()
            self.set_status("Google connecté.", True)
            self._refresh_google_status()
        elif res.get("error") and res.get("code") not in ("pending", None):
            self._oauth_timer.stop()

    def set_sub_tab(self, detail: str) -> None:
        """Nav 2 niveaux : le calendrier est la vue par defaut (detail='calendar'). No-op."""
        self._sub = str(detail) if detail else None
