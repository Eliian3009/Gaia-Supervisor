"""ui/trust_controls.py — Badge + activation Trust=1 avec confirmation.

Règle produit : Trust=1 est activable, mais UNIQUEMENT après un Oui
explicite dans une boîte de dialogue. Les mutations restent confirmées
une par une via trust_mode.check(..., user_confirmed=...).
"""
from __future__ import annotations

from typing import Any, Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QLabel, QMessageBox, QPushButton, QWidget


def _tm():
    try:
        from core import trust_mode
        return trust_mode
    except Exception:
        import trust_mode  # type: ignore
        return trust_mode


def confirm_activate_trust1(parent: Optional[QWidget] = None) -> bool:
    """Dialogue de confirmation pour monter en Trust=1."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setWindowTitle("Activer Trust=1 ?")
    box.setText(
        "Trust=1 active le mode autonomie supervisée.\n\n"
        "• Journal et budget d'actions obligatoires\n"
        "• Chaque action sensible exigera ENCORE votre confirmation\n"
        "• Le mode revient à Trust=0 au prochain démarrage\n\n"
        "Voulez-vous activer Trust=1 maintenant ?"
    )
    box.setStandardButtons(
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )
    box.setDefaultButton(QMessageBox.StandardButton.No)
    return box.exec() == QMessageBox.StandardButton.Yes


def activate_trust1_with_confirm(parent: Optional[QWidget] = None) -> dict[str, Any]:
    """Enchaîne dialogue UI → set_mode(trust1, user_confirmed=True)."""
    tm = _tm()
    if not confirm_activate_trust1(parent):
        return {"ok": False, "error": "activation annulée", "mode": tm.mode()}
    return tm.set_mode("trust1", user_confirmed=True)


def deactivate_trust0() -> dict[str, Any]:
    """Kill-switch immédiat, sans dialogue."""
    return _tm().set_mode("trust0")


class TrustBadge(QLabel):
    """Pastille cliquable Trust=0 / Trust=1."""

    mode_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("chip_badge")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(
            "Cliquer pour basculer Trust=0 ↔ Trust=1\n"
            "(Trust=1 demande toujours une confirmation)"
        )
        self.refresh()

    def refresh(self) -> None:
        m = _tm().mode()
        if m == "trust1":
            self.setText("⚡ TRUST=1")
            self.setStyleSheet(
                "QLabel { color: #c47a20; font-weight: 700; padding: 2px 8px; }"
            )
        else:
            self.setText("🛡 TRUST=0")
            self.setStyleSheet(
                "QLabel { color: #2f6b4f; font-weight: 700; padding: 2px 8px; }"
            )

    def mousePressEvent(self, event) -> None:  # noqa: N802
        tm = _tm()
        if tm.mode() == "trust1":
            deactivate_trust0()
        else:
            activate_trust1_with_confirm(self.window())
        self.refresh()
        self.mode_changed.emit(tm.mode())
        super().mousePressEvent(event)


def confirm_sensitive_tool(
    parent: Optional[QWidget],
    tool: str,
    *,
    reason: str = "",
    zone: str = "",
) -> bool:
    """Demande un Oui/Non avant une action sensible (ambre/rouge).

    Retourne True seulement si l'utilisateur clique Oui.
    En mode headless (pas de QApplication), retourne False (fail-safe).
    """
    try:
        from PyQt6.QtWidgets import QApplication
        if QApplication.instance() is None:
            return False
    except Exception:
        return False

    zone_lbl = f" [{zone}]" if zone else ""
    detail = reason.strip() or "Cette action est classée sensible."
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle("Confirmation requise")
    box.setText(f"Autoriser l'outil{zone_lbl} ?\n\n{tool}")
    box.setInformativeText(
        f"{detail}\n\n"
        "Trust=0/1 : aucune mutation hors zone verte sans votre accord."
    )
    box.setStandardButtons(
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )
    box.setDefaultButton(QMessageBox.StandardButton.No)
    return box.exec() == QMessageBox.StandardButton.Yes


class TrustChatButton(QPushButton):
    """Bouton Trust dans la barre du chat (à côté d'Envoyer)."""

    mode_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("trustChatButton")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(38)
        self.setToolTip(
            "Trust=0 : confirmation à chaque action sensible.\n"
            "Trust=1 : autonomie supervisée — activation + actions sensibles\n"
            "exigent toujours votre Oui."
        )
        self.clicked.connect(self._toggle)
        self.refresh()

    def refresh(self) -> None:
        m = _tm().mode()
        if m == "trust1":
            self.setText("⚡ Trust=1")
            self.setStyleSheet(
                "QPushButton { color: #c47a20; font-weight: 700; padding: 4px 10px; }"
            )
        else:
            self.setText("🛡 Trust=0")
            self.setStyleSheet(
                "QPushButton { color: #2f6b4f; font-weight: 700; padding: 4px 10px; }"
            )

    def _toggle(self) -> None:
        tm = _tm()
        if tm.mode() == "trust1":
            deactivate_trust0()
        else:
            activate_trust1_with_confirm(self.window())
        self.refresh()
        self.mode_changed.emit(tm.mode())


def make_trust_chat_button(parent=None) -> TrustChatButton:
    """Factory pour la barre de composition du chat."""
    return TrustChatButton(parent)

