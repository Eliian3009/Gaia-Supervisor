"""Interface novice Gaia-Opal — chat type ChatGPT + média + Autopilot."""
from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core.gaia_chat import GaiaAgent
from core.companion_vibes import COMPANION_VIBES, CompanionVibe, default_vibe
from core.gaia_common import GAIA_VERSION
from core.ui_mode import MODE_EXPERT, MODE_NOVICE
from ui.amber_glass_pill import AmberGlassPillButton
from ui.insight_mount import attach_insight_rail
from ui.pill_metrics import SUGGESTION_ROW_H, TAB_RELIEF, TAB_SPACING
from ui.controls import ModeSwitch, ToggleSwitch, novice_interactive_qss
from ui.media_bar import MediaBar
from ui.themes import get_t

SUGGESTIONS = list(default_vibe().suggestions)


class ChatBubble(QFrame):
    """Bulle user / réflexion / réponse — sans jargon technique."""

    def __init__(self, role: str, text: str, parent=None):
        super().__init__(parent)
        self.setObjectName(f"bubble_{role}")
        outer = QHBoxLayout(self)
        outer.setContentsMargins(4, 2, 4, 2)
        box = QFrame()
        box.setObjectName(f"bubble_inner_{role}")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(4)

        titles = {
            "user": ("Vous", "#3b82f6"),
            "thought": ("Réflexion", "#94a3b8"),
            "agent": ("Ga-ia", get_t().get("accent", "#e87830")),
            "action": ("Action", get_t().get("gold", "#e8a838")),
            "error": ("Oups", get_t().get("red", "#d94a28")),
        }
        title, color = titles.get(role, ("Ga-ia", "#e2e8f0"))
        head = QLabel(title)
        head.setStyleSheet(f"font-size:10px; font-weight:700; color:{color}; background:transparent;")
        lay.addWidget(head)

        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setMaximumWidth(560)
        body.setStyleSheet(f"font-size:13px; color:{get_t().get('ink', '#f5e6d0')}; background:transparent; line-height:1.45;")
        lay.addWidget(body)

        time_lbl = QLabel(datetime.now().strftime("%H:%M"))
        time_lbl.setStyleSheet("font-size:9px; color:#64748b; background:transparent;")
        lay.addWidget(time_lbl)

        if role == "user":
            outer.addStretch()
            outer.addWidget(box)
        else:
            outer.addWidget(box)
            outer.addStretch()

        t = get_t()
        accent, panel2, line = t["accent"], t["panel2"], t["line"]
        styles = {
            "user": "",  # défini dans novice_interactive_qss
            "thought": "",
            "agent": "",
            "action": f"QFrame#bubble_inner_action {{ background:{panel2}; border-radius:14px; border:1px solid {t.get('gold', '#e8a838')}; }}",
            "error": f"QFrame#bubble_inner_error {{ background:{panel2}; border-radius:14px; border:1px solid {t.get('red', '#d94a28')}; }}",
        }
        box.setStyleSheet(styles.get(role, styles.get("agent", "")))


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

        # ── Colonne chat ──
        chat_col = QWidget()
        chat_col.setObjectName("novice_chat_col")
        chat_lay = QVBoxLayout(chat_col)
        chat_lay.setContentsMargins(0, 0, 0, 0)
        chat_lay.setSpacing(0)

        header = QFrame()
        header.setObjectName("novice_header")
        header.setFixedHeight(52)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(16, 8, 16, 8)
        brand = QLabel("🧊 Ga-ia")
        brand.setStyleSheet("font-size:18px; font-weight:700; color:#5eead4;")
        hl.addWidget(brand)
        ver = QLabel(f"v{GAIA_VERSION}")
        ver.setStyleSheet("color:#94a3b8; font-size:11px; font-weight:600; padding-bottom:2px;")
        hl.addWidget(ver, 0, Qt.AlignmentFlag.AlignBottom)
        hl.addStretch()

        auto_row = QHBoxLayout()
        auto_row.setSpacing(8)
        auto_lbl = QLabel("Autonome")
        auto_lbl.setStyleSheet("color:#94a3b8; font-size:11px; font-weight:600;")
        auto_lbl.setToolTip("Autopilot — exécute des objectifs pour vous")
        auto_row.addWidget(auto_lbl)
        self._auto_toggle = ToggleSwitch(False)
        self._auto_toggle.toggled.connect(self._on_autopilot_toggle)
        auto_row.addWidget(self._auto_toggle)
        hl.addLayout(auto_row)

        self._mode_switch = ModeSwitch(MODE_NOVICE)
        self._mode_switch.mode_changed.connect(self._on_mode_switch)
        hl.addWidget(self._mode_switch)
        chat_lay.addWidget(header)

        # ── Ambiances « compagnon vivant » ──
        vibe_scroll = QScrollArea()
        vibe_scroll.setObjectName("novice_vibe_scroll")
        vibe_scroll.setFixedHeight(SUGGESTION_ROW_H)
        vibe_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        vibe_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        vibe_scroll.setFrameShape(QFrame.Shape.NoFrame)
        vibe_host = QWidget()
        vibe_row = QHBoxLayout(vibe_host)
        vibe_row.setContentsMargins(8, 4, 8, 4)
        vibe_row.setSpacing(4)
        self._vibe_group = QButtonGroup(self)
        self._vibe_group.setExclusive(True)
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
        chat_lay.addWidget(vibe_scroll)

        # ── Accès rapide modules (5 groupes) ──
        quick = QFrame()
        quick.setObjectName("novice_quick_bar")
        quick.setFixedHeight(SUGGESTION_ROW_H)
        ql = QHBoxLayout(quick)
        ql.setContentsMargins(10, 3, 10, 3)
        ql.setSpacing(TAB_SPACING)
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
        chat_lay.addWidget(quick)

        self.setStyleSheet(novice_interactive_qss())

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._msg_host = QWidget()
        self._msg_layout = QVBoxLayout(self._msg_host)
        self._msg_layout.setContentsMargins(12, 12, 12, 12)
        self._msg_layout.addStretch()
        self._scroll.setWidget(self._msg_host)
        chat_lay.addWidget(self._scroll, 1)

        self._chips_host = QWidget()
        self._chips_layout = QHBoxLayout(self._chips_host)
        self._chips_layout.setContentsMargins(12, 0, 12, 4)
        self._chips_layout.setSpacing(4)
        chat_lay.addWidget(self._chips_host)
        self._rebuild_suggestion_chips()

        input_bar = QFrame()
        input_bar.setObjectName("novice_input")
        input_bar.setFixedHeight(56)
        il = QHBoxLayout(input_bar)
        il.setContentsMargins(12, 8, 12, 8)
        self._input = QLineEdit()
        self._input.setPlaceholderText("Décrivez ce que vous voulez…")
        self._input.returnPressed.connect(self._send_message)
        self._input.setMinimumHeight(36)
        il.addWidget(self._input, 1)
        self._send_btn = AmberGlassPillButton("➤  Envoyer", relief=TAB_RELIEF)
        self._send_btn.setCheckable(False)
        self._send_btn.setObjectName("send_btn")
        self._send_btn.clicked.connect(self._send_message)
        il.addWidget(self._send_btn)
        chat_lay.addWidget(input_bar)

        root.addWidget(chat_col, 3)

        self.insight_rail = attach_insight_rail(root)

        # ── Colonne média (sous le rail insight) ──
        self._media = MediaBar()
        self._media.setMinimumWidth(220)
        self._media.setMaximumWidth(280)
        root.addWidget(self._media, 1)

    def _set_vibe(self, vibe: CompanionVibe) -> None:
        changed = vibe.id != self._current_vibe.id
        self._current_vibe = vibe
        self._rebuild_suggestion_chips()
        if changed:
            self._add_bubble(
                "action",
                f"{vibe.emoji} Ambiance {vibe.label} — {vibe.tagline}. "
                "Essayez une suggestion ci-dessous.",
            )

    def _rebuild_suggestion_chips(self) -> None:
        while self._chips_layout.count():
            item = self._chips_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for s in self._current_vibe.suggestions[:4]:
            b = AmberGlassPillButton(s, relief=TAB_RELIEF)
            b.setCheckable(False)
            b.setObjectName("chip")
            b.clicked.connect(lambda _=False, t=s: self._send_text(t))
            self._chips_layout.addWidget(b)
        self._chips_layout.addStretch()

    def _add_bubble(self, role: str, text: str) -> None:
        clean = text.replace("**", "")
        self._msg_layout.insertWidget(self._msg_layout.count() - 1, ChatBubble(role, clean))
        QTimer.singleShot(30, self._scroll_bottom)

    def _scroll_bottom(self) -> None:
        bar = self._scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _send_message(self) -> None:
        text = self._input.text().strip()
        if not text or self._busy:
            return
        self._input.clear()
        self._send_text(text)

    def _send_text(self, text: str) -> None:
        if self._busy:
            return
        self._busy = True
        self._send_btn.setEnabled(False)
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
                self._auto_toggle.block_sync(True)
                reply = to_friendly(self._agent.process("autopilot on"))
            elif low in ("autopilot off", "arrête l'autopilot", "desactive autopilot"):
                self._auto_toggle.block_sync(False)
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
            self._send_btn.setEnabled(True)
            self._sync_autopilot_badge()

    def _on_autopilot_toggle(self, on: bool) -> None:
        cmd = "autopilot on" if on else "autopilot off"
        try:
            from core.friendly_reply import to_friendly

            msg = to_friendly(self._agent.process(cmd))
            self._add_bubble("action", msg)
        except Exception as exc:
            self._add_bubble("error", str(exc))
            self._auto_toggle.block_sync(not on)

    def _refresh_autopilot_ui(self) -> None:
        try:
            from core import autopilot as ap

            self._auto_toggle.block_sync(ap.is_enabled())
        except Exception:
            pass

    def _sync_autopilot_badge(self) -> None:
        self._refresh_autopilot_ui()

    def _on_mode_switch(self, mode: str) -> None:
        if mode == MODE_EXPERT:
            self.mode_change_requested.emit("expert")

    def sync_mode(self, mode: str) -> None:
        """Synchronise le switch après bascule externe (ex. depuis la sidebar expert)."""
        self._mode_switch.sync_mode(mode)

    def _open_module_quick(self, app_id: str) -> None:
        """Ouvre un module en mode expert depuis la barre d'accès rapide."""
        from apps.registry import get_app

        app = get_app(app_id)
        label = app.title if app else app_id
        self._add_bubble("action", f"Ouverture « {label} » en mode expert…")
        self._mode_switch.sync_mode(MODE_EXPERT)
        self.mode_change_requested.emit("expert")
        self.open_app_requested.emit(app_id)

    def apply_theme(self) -> None:
        """Rafraîchit les styles selon le thème actif."""
        from ui.themes import get_t

        self.setStyleSheet(novice_interactive_qss())
        if hasattr(self, "_mode_switch"):
            self._mode_switch.apply_theme()
        if hasattr(self, "insight_rail"):
            t = get_t()
            self.insight_rail.apply_theme(t["panel"], t["line"])

    def stop(self) -> None:
        self._media.stop_all()
        if hasattr(self, "insight_rail"):
            self.insight_rail.stop_timers()
