"""Gaia-Opal v2 — shell conversation : chat plein écran, média, agent unique."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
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

from core.gaia_common import GAIA_VERSION
from core.agents import detect_agent, get_agent
from core.ui_mode import MODE_NOVICE
from gaia_chat import GaiaAgent
from ui.amber_glass_pill import AmberGlassPillButton, make_send_button
from ui.media_bar import MediaBar
from ui.pill_metrics import (
    CHAT_BUBBLE_MAX_W,
    SUGGESTION_ROW_H,
    TAB_RELIEF,
    TAB_SPACING,
    apply_composer_layout,
)
from ui.shell_chrome import AgentRail, ShellHeader
from ui.themes import THEME_DEFAULT, get_t


class MinimalBubble(QFrame):
    """Bulle chat."""

    def __init__(self, role: str, text: str, parent=None):
        super().__init__(parent)
        self.setObjectName(f"min_bubble_{role}")
        outer = QHBoxLayout(self)
        outer.setContentsMargins(24, 2, 24, 2)
        box = QFrame()
        box.setObjectName(f"min_inner_{role}")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(4)

        t = get_t()
        ink = t.get("ink", "#e8e0d8")
        accent = t.get("accent", "#c87840")
        muted = t.get("muted", "#8a8078")
        accent2 = t.get("accent2", accent)
        purple = t.get("purple", accent)
        labels = {
            "user": ("Vous", accent),
            "agent": ("Ga-ia", accent2),
            "tool": ("Action", t.get("gold", "#d4a040")),
            "knowledge": ("Savoir", purple),
            "thought": ("…", muted),
            "error": ("Erreur", t.get("red", "#e06050")),
        }
        title, color = labels.get(role, ("Ga-ia", ink))
        head = QLabel(title)
        head.setStyleSheet(f"font-size:11px;font-weight:600;color:{color};background:transparent;")
        lay.addWidget(head)
        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setMaximumWidth(CHAT_BUBBLE_MAX_W)
        body.setStyleSheet(f"font-size:16px;color:{ink};background:transparent;line-height:1.45;")
        lay.addWidget(body)

        if role == "user":
            outer.addStretch(1)
            outer.addWidget(box, 0, Qt.AlignmentFlag.AlignRight)
            outer.addStretch(2)
        else:
            outer.addStretch(2)
            outer.addWidget(box, 0, Qt.AlignmentFlag.AlignLeft)
            outer.addStretch(1)


class GaiaMinimalShell(QWidget):
    """Interface conversation — disposition v2."""

    open_app_requested = pyqtSignal(str)
    preview_requested = pyqtSignal(str)
    mode_change_requested = pyqtSignal(str)

    _SUGGESTIONS = (
        "Scanne le wifi",
        "Mon agenda",
        "Mémorise une note importante",
        "Génère une image",
        "Diagnostic système",
        "help",
    )

    def __init__(self, parent=None):
        super().__init__(parent)
        self._agent = GaiaAgent()
        self._busy = False
        self._specialist_id = "auto"
        self._media_open = False
        self._agent_buttons: dict[str, QPushButton] = {}
        self._build_ui()
        self._add_bubble(
            "agent",
            "Bonjour, je suis **Ga-ia**.\n\n"
            "Écrivez en français : wifi, agenda, mémoire, images, diagnostic…\n"
            "Choisissez un **agent** ou laissez le routage **automatique**.\n"
            "Je gère le savoir en interne · 📷/🎤 pour le média.",
        )
        self._refresh_autopilot()
        QTimer.singleShot(400, self._sync_autopilot)

    def _build_ui(self) -> None:
        self.setObjectName("gaia_minimal_root")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Chrome partagé (même composants que le mode expert) ──
        self.header = ShellHeader(MODE_NOVICE, THEME_DEFAULT, expert=False)
        self.header.agent_combo.currentIndexChanged.connect(self._on_agent_combo)
        self.header.drawer_toggled.connect(self._on_drawer)
        self.header.mode_changed.connect(self._on_mode_switch)
        self.header.auto_toggle.toggled.connect(self._on_autopilot)
        root.addWidget(self.header)

        self.agent_rail = AgentRail()
        self.agent_rail.agent_selected.connect(self._on_agent_chip)
        root.addWidget(self.agent_rail)

        self._agent_combo = self.header.agent_combo
        self._auto_toggle = self.header.auto_toggle
        self._mode_switch = self.header.mode_switch
        self._btn_media = self.header.btn_media
        self._agent_buttons = self.agent_rail._buttons

        # ── Corps : chat ──
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        chat_col = QVBoxLayout()
        chat_col.setContentsMargins(0, 0, 0, 0)
        chat_col.setSpacing(0)

        self._scroll = QScrollArea()
        self._scroll.setObjectName("minimal_chat_scroll")
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._chat_host = QWidget()
        self._chat_lay = QVBoxLayout(self._chat_host)
        self._chat_lay.setContentsMargins(0, 8, 0, 8)
        self._chat_lay.setSpacing(4)
        self._chat_lay.addStretch()
        self._scroll.setWidget(self._chat_host)
        chat_col.addWidget(self._scroll, 1)

        sug_wrap = QScrollArea()
        sug_wrap.setObjectName("suggestion_scroll")
        sug_wrap.setFixedHeight(SUGGESTION_ROW_H)
        sug_wrap.setWidgetResizable(True)
        sug_wrap.setFrameShape(QFrame.Shape.NoFrame)
        sug_wrap.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        sug_wrap.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sug_host = QWidget()
        sug_row = QHBoxLayout(sug_host)
        sug_row.setContentsMargins(10, 3, 10, 3)
        sug_row.setSpacing(TAB_SPACING)
        for s in self._SUGGESTIONS:
            chip = AmberGlassPillButton(s, relief=TAB_RELIEF)
            chip.setCheckable(False)
            chip.setObjectName("suggestion_chip")
            chip.clicked.connect(lambda _, t=s: self._use_suggestion(t))
            sug_row.addWidget(chip)
        sug_row.addStretch()
        sug_wrap.setWidget(sug_host)
        chat_col.addWidget(sug_wrap)

        composer = QFrame()
        composer.setObjectName("minimal_composer")
        cl = QHBoxLayout(composer)
        apply_composer_layout(composer)
        self._input = QLineEdit()
        self._input.setObjectName("minimal_input")
        self._input.setPlaceholderText("Demandez en langage courant…")
        self._input.returnPressed.connect(self._send)
        self._input.setMinimumHeight(42)
        cl.addWidget(self._input, 1)
        self._send_btn = make_send_button()
        self._send_btn.clicked.connect(self._send)
        cl.addWidget(self._send_btn)
        chat_col.addWidget(composer)

        self._media_wrap = QFrame()
        self._media_wrap.setObjectName("media_drawer")
        self._media_wrap.setVisible(False)
        self._media_wrap.setMaximumHeight(0)
        mw = QVBoxLayout(self._media_wrap)
        mw.setContentsMargins(8, 0, 8, 8)
        self._media = MediaBar()
        mw.addWidget(self._media)
        chat_col.addWidget(self._media_wrap)

        body_host = QWidget()
        body_host.setLayout(chat_col)
        body.addWidget(body_host, 1)

        body_widget = QWidget()
        body_widget.setLayout(body)
        root.addWidget(body_widget, 1)

    def _on_agent_combo(self, _index: int) -> None:
        agent_id = self._agent_combo.currentData()
        if agent_id:
            self._on_agent_chip(str(agent_id))

    def _on_agent_chip(self, agent_id: str) -> None:
        self._specialist_id = agent_id
        agent = get_agent(agent_id)
        self._agent.set_specialist(agent_id)
        for aid, pill in self._agent_buttons.items():
            if pill.isVisible():
                pill.setChecked(aid == agent_id)
        for i in range(self._agent_combo.count()):
            if self._agent_combo.itemData(i) == agent_id:
                self._agent_combo.blockSignals(True)
                self._agent_combo.setCurrentIndex(i)
                self._agent_combo.blockSignals(False)
                break
        pill = self._agent_buttons.get(agent_id)
        if pill is not None and isinstance(pill, QPushButton):
            pill.setChecked(True)
        if agent_id != "auto" and agent.app_ids:
            self.open_app_requested.emit(agent.app_ids[0])

    def _on_drawer(self, key: str, checked: bool) -> None:
        if key == "media":
            self._media_open = checked
            self._media_wrap.setVisible(checked)
            self._media_wrap.setMaximumHeight(280 if checked else 0)

    def _toggle_media(self) -> None:
        self._on_drawer("media", self._btn_media.isChecked())

    def _use_suggestion(self, text: str) -> None:
        self._input.setText(text)
        self._input.setFocus()
        if text.endswith("…"):
            self._input.setCursorPosition(len(text) - 1)
        elif text != "help":
            self._send()
        else:
            self._input.setText("help")
            self._send()

    def _add_bubble(self, role: str, text: str) -> None:
        self._chat_lay.insertWidget(self._chat_lay.count() - 1, MinimalBubble(role, text))
        QTimer.singleShot(40, self._scroll_to_end)

    def _scroll_to_end(self) -> None:
        bar = self._scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _send(self) -> None:
        text = self._input.text().strip()
        if not text or self._busy:
            return
        self._input.clear()
        self._add_bubble("user", text)
        self._busy = True
        self._send_btn.setEnabled(False)
        detected = detect_agent(text, None if self._specialist_id == "auto" else self._specialist_id)
        if self._specialist_id == "auto" and detected.id != "auto":
            self._add_bubble("thought", f"→ {detected.icon} {detected.label}")
        self._add_bubble("thought", "Réflexion…")
        QTimer.singleShot(30, lambda: self._run_agent(text))

    def _run_agent(self, text: str) -> None:
        try:
            reply = self._agent.process(text)
            self._remove_last_thought()
            role = "agent"
            if any(k in text.lower() for k in ("savoir", "mémorise", "memorise", "retiens", "indexe")):
                role = "knowledge"
            if self._agent.last_tool_results:
                for tr in self._agent.last_tool_results[:3]:
                    name = tr.get("name", "?")
                    res = tr.get("result", {})
                    summary = res.get("message") or res.get("result") or str(res)[:200]
                    self._add_bubble("tool", f"**{name}**\n{summary}")
            self._add_bubble(role, reply)
            if self._agent.last_app_id and self._agent.last_app_id not in ("cube", "knowledge"):
                self.open_app_requested.emit(self._agent.last_app_id)
        except Exception as e:
            self._remove_last_thought()
            self._add_bubble("error", str(e))
        finally:
            self._busy = False
            self._send_btn.setEnabled(True)
            self._input.setFocus()

    def _remove_last_thought(self) -> None:
        for i in range(self._chat_lay.count() - 2, -1, -1):
            w = self._chat_lay.itemAt(i).widget()
            if isinstance(w, MinimalBubble) and w.objectName() == "min_bubble_thought":
                self._chat_lay.removeWidget(w)
                w.deleteLater()
                break

    def _on_autopilot(self, on: bool) -> None:
        self._agent.process("autopilot on" if on else "autopilot off")
        self._refresh_autopilot()

    def _refresh_autopilot(self) -> None:
        try:
            from core import autopilot as ap
            on = ap.is_enabled()
            self._auto_toggle.blockSignals(True)
            self._auto_toggle.setChecked(on)
            self._auto_toggle.blockSignals(False)
        except Exception:
            pass

    def _sync_autopilot(self) -> None:
        self._refresh_autopilot()

    def _on_mode_switch(self, mode: str) -> None:
        self.mode_change_requested.emit(mode)

    def sync_mode(self, mode: str) -> None:
        self.header.sync_mode(mode)

    def set_shell_chrome_visible(self, visible: bool) -> None:
        """Masque header + rail agents (évite double chrome sur apps chat)."""
        self.header.setVisible(visible)
        self.agent_rail.setVisible(visible)

    def stop(self) -> None:
        if hasattr(self._media, "stop_all"):
            self._media.stop_all()
        elif hasattr(self._media, "stop"):
            self._media.stop()

    def apply_theme(self) -> None:
        from ui.minimal_qss import minimal_shell_qss
        from ui.themes import get_t

        self.setStyleSheet(minimal_shell_qss(get_t()))
