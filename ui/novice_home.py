"""Interface novice Gaia-Opal — chat type ChatGPT + média + Autopilot."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.gaia_chat import GaiaAgent
from core.companion_vibes import CompanionVibe, default_vibe
from core.ui_mode import MODE_EXPERT
from ui.insight_mount import attach_insight_rail
from ui.controls import novice_interactive_qss
from ui.chat_bubble import ChatBubble
from ui.media_bar import MediaBar
from ui.themes import get_t
from ui.novice_header import NoviceHeader
from ui.novice_chat_column import NoviceChatColumn

SUGGESTIONS = list(default_vibe().suggestions)


class NoviceHome(QWidget):
    """Accueil mode novice — seule interface visible par défaut."""

    open_app_requested = pyqtSignal(str)
    preview_requested = pyqtSignal(str)
    mode_change_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._agent = GaiaAgent()
        self._busy = False
        self._current_vibe: CompanionVibe = default_vibe()
        self._build_ui()
        self._add_bubble(
            "agent",
            "Bonjour, je suis **Ga-ia** — votre compagnon local.\n\n"
            "Parlez-moi naturellement : voix, images, scénarios, agenda, caméra, domotique…\n\n"
            f"{self._current_vibe.greeting_hint}\n\n"
            "Choisissez une **ambiance** ci-dessous — les suggestions s'adaptent.",
        )
        self._refresh_autopilot_ui()
        QTimer.singleShot(500, self._sync_autopilot_badge)

    def _build_ui(self) -> None:
        self.setObjectName("novice_root")
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Colonne chat
        self._chat_col = NoviceChatColumn()
        self._chat_col.message_sent.connect(self._send_text)
        root.addWidget(self._chat_col, 3)

        # Header (au-dessus du chat)
        self._header = NoviceHeader()
        self._header.auto_toggle.toggled.connect(self._on_autopilot_toggle)
        self._header.mode_switch.mode_changed.connect(self._on_mode_switch)

        # Ambiances
        self._build_vibe_selector()

        # Accès rapide modules
        self._build_quick_bar()

        self.setStyleSheet(novice_interactive_qss())

        self.insight_rail = attach_insight_rail(root)

        # Colonne média
        self._media = MediaBar()
        self._media.setMinimumWidth(220)
        self._media.setMaximumWidth(280)
        root.addWidget(self._media, 1)

    def _build_vibe_selector(self) -> None:
        vibe_scroll = QScrollArea()
        vibe_scroll.setObjectName("novice_vibe_scroll")
        vibe_scroll.setFixedHeight(40)
        vibe_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        vibe_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        vibe_scroll.setFrameShape(QFrame.Shape.NoFrame)
        vibe_host = QWidget()
        vibe_row = QHBoxLayout(vibe_host)
        vibe_row.setContentsMargins(8, 4, 8, 4)
        vibe_row.setSpacing(4)
        self._vibe_group = QButtonGroup(self)
        self._vibe_group.setExclusive(True)
        from core.companion_vibes import COMPANION_VIBES
        for vibe in COMPANION_VIBES:
            btn = QPushButton(f"{vibe.emoji} {vibe.label}")
            btn.setObjectName("vibe")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(f"{vibe.tagline}\nModules : {', '.join(vibe.gaia_modules)}")
            self._vibe_group.addButton(btn)
            vibe_row.addWidget(btn)
            btn.clicked.connect(lambda _=False, v=vibe: self._set_vibe(v))
            if vibe.id == self._current_vibe.id:
                btn.setChecked(True)
        vibe_row.addStretch()
        vibe_scroll.setWidget(vibe_host)
        vibe_scroll.setWidgetResizable(True)

    def _build_quick_bar(self) -> None:
        quick = QFrame()
        quick.setObjectName("novice_quick_bar")
        quick.setFixedHeight(40)
        ql = QHBoxLayout(quick)
        ql.setContentsMargins(10, 3, 10, 3)
        ql.setSpacing(4)
        from core.module_ergonomics import nav_groups_simple
        for emoji, short, ids in nav_groups_simple():
            btn = QPushButton(f"{emoji} {short}")
            btn.setObjectName("quick_mod")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(f"Ouvrir {short} en mode expert")
            tip = ids[0] if ids else "chat"
            btn.clicked.connect(lambda _=False, a=tip: self._open_module_quick(a))
            ql.addWidget(btn)
        ql.addStretch()

    def _set_vibe(self, vibe: CompanionVibe) -> None:
        changed = vibe.id != self._current_vibe.id
        self._current_vibe = vibe
        self._chat_col.rebuild_chips(self._current_vibe.suggestions)
        if changed:
            self._add_bubble(
                "action",
                f"{vibe.emoji} Ambiance {vibe.label} — {vibe.tagline}. "
                "Essayez une suggestion ci-dessous.",
            )

    def _add_bubble(self, role: str, text: str) -> None:
        self._chat_col.add_bubble(role, text)

    def _send_text(self, text: str) -> None:
        if self._busy:
            return
        self._busy = True
        self._chat_col.set_busy(True)
        self._add_bubble("user", text)
        self._handle_media_commands(text)

        from core.friendly_reply import describe_user_request, to_friendly

        reflection = describe_user_request(text)
        self._add_bubble("thought", reflection)
        QTimer.singleShot(120, lambda: self._run_agent(text))

    def _handle_media_commands(self, text: str) -> None:
        low = text.lower()
        cam_keys = ("caméra", "camera", "webcam", "voir", "regarde", "montre la cam")
        mic_keys = ("micro", "microphone", "parle", "écoute", "ecoute")
        hide_cam = ("cache la cam", "masque la cam", "éteins la cam", "eteins la cam")
        if any(k in low for k in hide_cam):
            if self._media.btn_cam.isChecked():
                self._media.btn_cam.setChecked(False)
                self._media._toggle_camera(False)
            self._add_bubble("action", "J'ai masqué la caméra.")
            return
        if any(k in low for k in cam_keys) and any(
            w in low for w in ("active", "allume", "montre", "ouvre", "démarre", "demarre", "lance")
        ):
            if not self._media.btn_cam.isChecked():
                self._media.btn_cam.setChecked(True)
                self._media._toggle_camera(True)
            self._add_bubble("action", "Caméra activée — regardez le panneau à droite.")
        if any(k in low for k in mic_keys) and any(
            w in low for w in ("active", "allume", "ouvre", "démarre", "demarre", "lance", "écoute")
        ):
            if not self._media.btn_mic.isChecked():
                self._media.btn_mic.setChecked(True)
                self._media._toggle_mic(True)
            self._add_bubble("action", "Micro activé — vous pouvez parler.")

    def _run_agent(self, text: str) -> None:
        try:
            from core.friendly_reply import to_friendly

            low = text.lower().strip()
            if low in ("autopilot on", "active l'autopilot", "mode autonome", "active autopilot"):
                self._header.auto_toggle.block_sync(True)
                reply = to_friendly(self._agent.process("autopilot on"))
            elif low in ("autopilot off", "arrête l'autopilot", "desactive autopilot"):
                self._header.auto_toggle.block_sync(False)
                reply = to_friendly(self._agent.process("autopilot off"))
            else:
                raw = self._agent.process(text)
                reply = to_friendly(raw)
            self._add_bubble("agent", reply)
            self.preview_requested.emit(reply[:400])
            if self._agent.last_app_id and self._agent.last_app_id != "cube":
                pass  # novice : rester sur le chat, pas d'ouverture module
        except Exception as exc:
            self._add_bubble("error", f"Une erreur s'est produite : {exc}")
        finally:
            self._busy = False
            self._chat_col.set_busy(False)
            self._sync_autopilot_badge()

    def _on_autopilot_toggle(self, on: bool) -> None:
        cmd = "autopilot on" if on else "autopilot off"
        try:
            from core.friendly_reply import to_friendly

            msg = to_friendly(self._agent.process(cmd))
            self._add_bubble("action", msg)
        except Exception as exc:
            self._add_bubble("error", str(exc))
            self._header.auto_toggle.block_sync(not on)

    def _refresh_autopilot_ui(self) -> None:
        try:
            from core import autopilot as ap

            self._header.auto_toggle.block_sync(ap.is_enabled())
        except Exception:
            pass

    def _sync_autopilot_badge(self) -> None:
        self._refresh_autopilot_ui()

    def _on_mode_switch(self, mode: str) -> None:
        if mode == MODE_EXPERT:
            self.mode_change_requested.emit("expert")

    def sync_mode(self, mode: str) -> None:
        self._header.mode_switch.sync_mode(mode)

    def _open_module_quick(self, app_id: str) -> None:
        from apps.registry import get_app

        app = get_app(app_id)
        label = app.title if app else app_id
        self._add_bubble("action", f"Ouverture « {label} » en mode expert…")
        self._header.mode_switch.sync_mode(MODE_EXPERT)
        self.mode_change_requested.emit("expert")
        self.open_app_requested.emit(app_id)

    def apply_theme(self) -> None:
        self.setStyleSheet(novice_interactive_qss())
        self._header.mode_switch.apply_theme()
        if hasattr(self, "insight_rail"):
            t = get_t()
            self.insight_rail.apply_theme(t["panel"], t["line"])

    def stop(self) -> None:
        self._media.stop_all()
        if hasattr(self, "insight_rail"):
            self.insight_rail.stop_timers()
