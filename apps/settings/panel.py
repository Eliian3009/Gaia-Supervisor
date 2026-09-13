"""Paramètres — synchronisation comptes et métadonnées."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from apps.base import BaseAppPanel


class SettingsPanel(BaseAppPanel):
    APP_ID = "settings"
    TITLE = "Paramètres"
    DESCRIPTION = "Synchroniser courriel, agenda, calendrier, contacts et métadonnées."
    ICON = "⚙"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        tabs = QTabWidget()
        accounts = QWidget()
        acc_lay = QVBoxLayout(accounts)
        acc_lay.setContentsMargins(0, 8, 0, 0)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Compte", "État", "Services"])
        acc_lay.addWidget(self.table, 1)

        row = QHBoxLayout()
        sync_btn = QPushButton("🔄 Synchroniser tout")
        sync_btn.clicked.connect(self._sync_all)
        sync_btn.setToolTip("Synchroniser tous les comptes (agenda, mail, contacts)")
        row.addWidget(sync_btn)
        google_btn = QPushButton("Connecter Google")
        google_btn.clicked.connect(lambda: self.open_app_requested.emit("agenda"))
        google_btn.setToolTip("Cle connecter Google Calendar pour sync agenda")
        row.addWidget(google_btn)
        ms_btn = QPushButton("Connecter Microsoft")
        ms_btn.clicked.connect(lambda: self.open_app_requested.emit("mail"))
        ms_btn.setToolTip("Cle connecter Microsoft (OAuth v1.1) pour sync courriel")
        row.addWidget(ms_btn)
        acc_lay.addLayout(row)

        meta = QLabel(
            "Les métadonnées (agenda, courriel, contacts) sont synchronisées selon les comptes "
            "connectés. OAuth : configurez config/oauth.json et GAIA_OAUTH_UI=1."
        )
        meta.setWordWrap(True)
        meta.setStyleSheet("color:#888; font-size:11px;")
        acc_lay.addWidget(meta)

        tabs.addTab(accounts, "Comptes")
        try:
            from ui.provider_page import ProviderPage

            self.provider_page = ProviderPage(self)
            tabs.addTab(self.provider_page, "Providers IA")
        except Exception as exc:
            fallback = QLabel(f"Providers IA indisponibles : {exc}")
            fallback.setWordWrap(True)
            tabs.addTab(fallback, "Providers IA")
        self.body_layout.addWidget(tabs, 1)

    def set_sub_tab(self, detail: str) -> None:
        """Nav 2 niveaux : stocke la sous-section demandee (format/skin/accounts/debug/benchmark)."""
        self._sub = str(detail) if detail else None
        # Le panneau Settings est un tableau de comptes ; pas d'onglet dedie.

    def refresh(self) -> None:
        res = self.call_tool("account_sync_status")
        accounts = []
        if res.get("ok"):
            payload = res.get("result") or res
            accounts = payload.get("accounts", []) if isinstance(payload, dict) else []
        self.table.setRowCount(len(accounts))
        for i, acc in enumerate(accounts):
            self.table.setItem(i, 0, QTableWidgetItem(acc.get("label", acc.get("id", "?"))))
            state = "Connecté ✓" if acc.get("connected") else ("Configuré" if acc.get("configured") else "Non configuré")
            self.table.setItem(i, 1, QTableWidgetItem(state))
            self.table.setItem(i, 2, QTableWidgetItem(acc.get("scopes", "")))

    def _sync_all(self) -> None:
        res = self.call_tool("account_sync_metadata", service="all")
        self.present_result("Synchronisation", res)
        self.refresh()
