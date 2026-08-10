"""Gaia-Opal v2 — shell conversation : chat plein écran, tiroirs savoir/média, agent unique."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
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
from core.agents import AGENTS, detect_agent, get_agent
from core.ui_mode import MODE_NOVICE
from gaia_chat import GaiaAgent
from ui.agent_tokens import agent_pill_qss
from ui.controls import ModeSwitch, ToggleSwitch
from ui.knowledge_drawer import KnowledgeDrawer
from ui.media_bar import MediaBar
from ui.themes import get_t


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
        labels = {
            "user": ("Vous", accent),
            "agent": ("Ga-ia", "#7dd3c0"),
            "tool": ("Action", t.get("gold", "#d4a040")),
            "knowledge": ("Savoir", "#a78bfa"),
            "thought": ("…", muted),
            "error": ("Erreur", t.get("red", "#e06050")),
        }
        title, color = labels.get(role, ("Ga-ia", ink))
        head = QLabel(title)
        head.setStyleSheet(f"font-size:9px;font-weight:600;color:{color};background:transparent;")
        lay.addWidget(head)
        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setMaximumWidth(720)
        body.setStyleSheet(f"font-size:14px;color:{ink};background:transparent;line-height:1.45;")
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
        "Cherche dans le savoir",
        "Génère une image",
        "Diagnostic système",
        "help",
    )

    def __init__(self, parent=None):
        super().__init__(parent)
        self._agent = GaiaAgent()
        self._busy = False
        self._specialist_id = "auto"
        self._knowledge_open = False
        self._media_open = False
        self._agent_buttons: dict[str, QPushButton] = {}
        self._build_ui()
        self._add_bubble(
            "agent",
            "Bonjour, je suis **Ga-ia**.\n\n"
            "Écrivez en français : wifi, agenda, savoir, images, diagnostic…\n"
            "Choisissez un **agent** ou laissez le routage **automatique**.\n"
            "🧠 ouvre le savoir · 📷/🎤 le média.",
        )
        self._refresh_autopilot()
        QTimer.singleShot(400, self._sync_autopilot)

    def _build_ui(self) -> None:
        self.setObjectName("gaia_minimal_root")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── En-tête unique ──
        header = QFrame()
        header.setObjectName("minimal_header")
        header.setFixedHeight(48)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(16, 0, 12, 0)
        hl.setSpacing(10)

        brand = QLabel("Ga-ia")
        brand.setObjectName("minimal_brand")
        hl.addWidget(brand)

        self._agent_combo = QComboBox()
        self._agent_combo.setObjectName("agent_combo")
        self._agent_combo.setMinimumWidth(160)
        for agent in AGENTS:
            label = f"{agent.icon}  {agent.label}"
            if agent.id == "auto":
                label += "  (auto)"
            self._agent_combo.addItem(label, agent.id)
        self._agent_combo.currentIndexChanged.connect(self._on_agent_combo)
        hl.addWidget(self._agent_combo)

        hl.addStretch(1)

        self._btn_media = QPushButton("📷")
        self._btn_media.setObjectName("header_tool_btn")
        self._btn_media.setCheckable(True)
        self._btn_media.setFixedSize(34, 34)
        self._btn_media.setToolTip("Caméra et micro")
        self._btn_media.clicked.connect(self._toggle_media)
        hl.addWidget(self._btn_media)

        self._btn_knowledge = QPushButton("🧠")
        self._btn_knowledge.setObjectName("header_tool_btn")
        self._btn_knowledge.setCheckable(True)
        self._btn_knowledge.setFixedSize(34, 34)
        self._btn_knowledge.setToolTip("Centre d'intelligence")
        self._btn_knowledge.clicked.connect(self._toggle_knowledge)
        hl.addWidget(self._btn_knowledge)

        auto_lbl = QLabel("Auto")
        auto_lbl.setObjectName("minimal_muted")
        hl.addWidget(auto_lbl)
        self._auto_toggle = ToggleSwitch(False)
        self._auto_toggle.toggled.connect(self._on_autopilot)
        hl.addWidget(self._auto_toggle)

        self._mode_switch = ModeSwitch(MODE_NOVICE)
        self._mode_switch.mode_changed.connect(self._on_mode_switch)
        hl.addWidget(self._mode_switch)
        root.addWidget(header)

        # ── Rail agents (pills colorées) ──
        agent_rail = QFrame()
        agent_rail.setObjectName("minimal_agent_rail")
        agent_rail.setFixedHeight(40)
        ar_lay = QHBoxLayout(agent_rail)
        ar_lay.setContentsMargins(16, 4, 16, 4)
        ar_lay.setSpacing(6)
        for agent in AGENTS:
            pill = QPushButton(f"{agent.icon} {agent.label}")
            pill.setObjectName(f"agent_pill_{agent.id}")
            pill.setCursor(Qt.CursorShape.PointingHandCursor)
            pill.setCheckable(True)
            pill.setStyleSheet(agent_pill_qss(agent, selected=agent.id == "auto"))
            pill.clicked.connect(lambda _, aid=agent.id: self._on_agent_chip(aid))
            self._agent_buttons[agent.id] = pill
            ar_lay.addWidget(pill)
        ar_lay.addStretch()
        root.addWidget(agent_rail)

        # ── Corps : chat + tiroir savoir ──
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
        sug_wrap.setFixedHeight(36)
        sug_wrap.setWidgetResizable(True)
        sug_wrap.setFrameShape(QFrame.Shape.NoFrame)
        sug_wrap.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        sug_wrap.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sug_host = QWidget()
        sug_row = QHBoxLayout(sug_host)
        sug_row.setContentsMargins(16, 4, 16, 4)
        sug_row.setSpacing(6)
        for s in self._SUGGESTIONS:
            chip = QPushButton(s)
            chip.setObjectName("suggestion_chip")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.clicked.connect(lambda _, t=s: self._use_suggestion(t))
            sug_row.addWidget(chip)
        sug_row.addStretch()
        sug_wrap.setWidget(sug_host)
        chat_col.addWidget(sug_wrap)

        composer = QFrame()
        composer.setObjectName("minimal_composer")
        cl = QHBoxLayout(composer)
        cl.setContentsMargins(16, 10, 16, 10)
        cl.setSpacing(8)
        self._input = QLineEdit()
        self._input.setObjectName("minimal_input")
        self._input.setPlaceholderText("Demandez en langage courant…")
        self._input.returnPressed.connect(self._send)
        self._input.setMinimumHeight(42)
        cl.addWidget(self._input, 1)
        self._send_btn = QPushButton("→")
        self._send_btn.setObjectName("send_btn")
        self._send_btn.setFixedSize(42, 42)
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

        self._knowledge = KnowledgeDrawer()
        self._knowledge.setVisible(False)
        self._knowledge.setFixedWidth(0)
        self._knowledge.closed.connect(self._close_knowledge)
        body.addWidget(self._knowledge)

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
            if isinstance(pill, QPushButton) and pill.isVisible():
                pill.setStyleSheet(agent_pill_qss(get_agent(aid), selected=(aid == agent_id)))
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

    def _toggle_knowledge(self) -> None:
        self._knowledge_open = self._btn_knowledge.isChecked()
        if self._knowledge_open:
            self._knowledge.setVisible(True)
            self._knowledge.setFixedWidth(360)
            self._knowledge.refresh_stats()
        else:
            self._close_knowledge()

    def _close_knowledge(self) -> None:
        self._knowledge_open = False
        self._btn_knowledge.setChecked(False)
        self._knowledge.setFixedWidth(0)
        self._knowledge.setVisible(False)

    def _toggle_media(self) -> None:
        self._media_open = self._btn_media.isChecked()
        self._media_wrap.setVisible(self._media_open)
        self._media_wrap.setMaximumHeight(280 if self._media_open else 0)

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
            role = "knowledge" if self._specialist_id == "knowledge" or any(
                k in text.lower() for k in ("savoir", "mémorise", "memorise", "retiens", "indexe")
            ) else "agent"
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
        self._mode_switch.sync_mode(mode)

    def stop(self) -> None:
        if hasattr(self._media, "stop_all"):
            self._media.stop_all()
        elif hasattr(self._media, "stop"):
            self._media.stop()

    def apply_theme(self) -> None:
        from ui.minimal_qss import minimal_shell_qss
        from ui.themes import get_t

        self.setStyleSheet(minimal_shell_qss(get_t()))
