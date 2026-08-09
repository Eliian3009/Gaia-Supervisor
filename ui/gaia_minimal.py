"""Gaia-Opal — interface minimaliste : chat + agents spécialisés + centre d'intelligence."""
from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.gaia_common import GAIA_VERSION
from core.knowledge import (
    add_knowledge,
    chunk_and_index,
    format_hits_for_chat,
    list_recent_facts,
    remember_fact,
    search_all,
    status as knowledge_status,
)
from core.specialist_agents import AGENTS, detect_agent, get_agent
from core.ui_mode import MODE_EXPERT, MODE_NOVICE
from gaia_chat import GaiaAgent
from ui.controls import ModeSwitch, ToggleSwitch
from ui.media_bar import MediaBar
from ui.themes import get_t


class MinimalBubble(QFrame):
    """Bulle chat épurée."""

    def __init__(self, role: str, text: str, parent=None):
        super().__init__(parent)
        self.setObjectName(f"min_bubble_{role}")
        outer = QHBoxLayout(self)
        outer.setContentsMargins(8, 3, 8, 3)
        box = QFrame()
        box.setObjectName(f"min_inner_{role}")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(6)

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
        head.setStyleSheet(f"font-size:10px;font-weight:600;color:{color};background:transparent;")
        lay.addWidget(head)

        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        body.setMaximumWidth(640)
        body.setStyleSheet(f"font-size:14px;color:{ink};background:transparent;line-height:1.5;")
        lay.addWidget(body)

        if role == "user":
            outer.addStretch()
            outer.addWidget(box)
        else:
            outer.addWidget(box)
            outer.addStretch()

        bg = {
            "user": t.get("panel2", "#1e1a18"),
            "agent": t.get("panel", "#141210"),
            "tool": "#1a1814",
            "knowledge": "#18141f",
            "error": "#201418",
        }.get(role, t.get("panel", "#141210"))
        border = color if role in ("user", "tool", "knowledge") else t.get("line", "#2a2420")
        box.setStyleSheet(
            f"QFrame#min_inner_{role} {{ background:{bg}; border-radius:16px;"
            f" border:1px solid {border}; }}"
        )


class KnowledgeCenter(QFrame):
    """Panneau latéral — ajout, chunking, recherche du savoir Gaia."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("knowledge_center")
        self.setMinimumWidth(300)
        self.setMaximumWidth(420)
        self._build()
        self.refresh_stats()

    def _build(self) -> None:
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        t = get_t()
        ink, muted, accent = t.get("ink", "#e8e0d8"), t.get("muted", "#8a8078"), t.get("accent", "#c87840")

        title = QLabel("Centre d'intelligence")
        title.setStyleSheet(f"font-size:16px;font-weight:700;color:{accent};")
        lay.addWidget(title)

        sub = QLabel("Ajoutez du savoir · indexez · recherchez")
        sub.setStyleSheet(f"font-size:11px;color:{muted};")
        lay.addWidget(sub)

        self._stats = QLabel("—")
        self._stats.setWordWrap(True)
        self._stats.setStyleSheet(f"font-size:11px;color:{muted};padding:8px;background:{t.get('panel2','#1e1a18')};border-radius:8px;")
        lay.addWidget(self._stats)

        lay.addWidget(QLabel("Ajouter au savoir"))
        self._add_input = QPlainTextEdit()
        self._add_input.setPlaceholderText("Texte, note, procédure, fait à retenir…")
        self._add_input.setMaximumHeight(100)
        lay.addWidget(self._add_input)

        self._title_input = QLineEdit()
        self._title_input.setPlaceholderText("Titre (optionnel)")
        lay.addWidget(self._title_input)

        btn_row = QHBoxLayout()
        self._btn_add = QPushButton("Ajouter")
        self._btn_add.clicked.connect(self._on_add)
        self._btn_index = QPushButton("Indexer tout")
        self._btn_index.clicked.connect(self._on_index)
        btn_row.addWidget(self._btn_add)
        btn_row.addWidget(self._btn_index)
        lay.addLayout(btn_row)

        lay.addWidget(QLabel("Rechercher"))
        search_row = QHBoxLayout()
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("Question sur le savoir…")
        self._search_input.returnPressed.connect(self._on_search)
        search_row.addWidget(self._search_input)
        btn_s = QPushButton("🔍")
        btn_s.setFixedWidth(36)
        btn_s.clicked.connect(self._on_search)
        search_row.addWidget(btn_s)
        lay.addLayout(search_row)

        self._results = QTextEdit()
        self._results.setReadOnly(True)
        self._results.setPlaceholderText("Résultats de recherche…")
        lay.addWidget(self._results, 1)

        lay.addWidget(QLabel("Faits récents"))
        self._facts = QTextEdit()
        self._facts.setReadOnly(True)
        self._facts.setMaximumHeight(120)
        lay.addWidget(self._facts)

    def refresh_stats(self) -> None:
        st = knowledge_status()
        self._stats.setText(
            f"📄 Docs indexés : {st.get('docs_indexed', 0)}\n"
            f"🧠 Faits : {st.get('facts', 0)} · Vault : {st.get('vault_chunks', 0)}\n"
            f"📥 Ingest : {st.get('ingest_files', 0)} fichier(s)"
        )
        lines = []
        for f in list_recent_facts(8):
            lines.append(f"• {(f.get('text') or '')[:60]}")
        self._facts.setPlainText("\n".join(lines) if lines else "Aucun fait pour l'instant.")

    def _on_add(self) -> None:
        text = self._add_input.toPlainText().strip()
        if not text:
            return
        title = self._title_input.text().strip()
        res = add_knowledge(text, title=title)
        self._add_input.clear()
        self._title_input.clear()
        self.refresh_stats()
        msg = res.get("message", "Ajouté.")
        self._results.setPlainText(msg)

    def _on_index(self) -> None:
        res = chunk_and_index()
        self.refresh_stats()
        self._results.setPlainText(res.get("message", "Indexation terminée."))

    def _on_search(self) -> None:
        q = self._search_input.text().strip()
        if not q:
            return
        res = search_all(q)
        self._results.setPlainText(format_hits_for_chat(res))


class GaiaMinimalShell(QWidget):
    """Interface unique : chat NL + agents + centre d'intelligence."""

    open_app_requested = pyqtSignal(str)
    preview_requested = pyqtSignal(str)
    mode_change_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._agent = GaiaAgent()
        self._busy = False
        self._specialist_id = "auto"
        self._knowledge_open = False
        self._build_ui()
        self._add_bubble(
            "agent",
            "Bonjour — je suis **Ga-ia**.\n\n"
            "Parlez naturellement : *« scanne le wifi »*, *« ajoute au savoir que… »*, "
            "*« génère une image de… »*, *« mon agenda »*…\n\n"
            "Choisissez un **agent** ou laissez **Ga-ia** router pour vous.\n"
            "Le **centre d'intelligence** 🧠 garde tout votre savoir.",
        )
        self._refresh_autopilot()
        QTimer.singleShot(400, self._sync_autopilot)

    def _build_ui(self) -> None:
        self.setObjectName("gaia_minimal_root")
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        main = QWidget()
        main.setObjectName("gaia_minimal_main")
        ml = QVBoxLayout(main)
        ml.setContentsMargins(0, 0, 0, 0)
        ml.setSpacing(0)

        # ── Header minimal ──
        header = QFrame()
        header.setObjectName("minimal_header")
        header.setFixedHeight(52)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(20, 0, 16, 0)

        brand = QLabel("Ga-ia")
        brand.setStyleSheet("font-size:20px;font-weight:300;letter-spacing:1px;color:#e8e0d8;")
        hl.addWidget(brand)
        ver = QLabel(GAIA_VERSION)
        ver.setStyleSheet("color:#6a6258;font-size:10px;margin-left:4px;")
        hl.addWidget(ver, 0, Qt.AlignmentFlag.AlignBottom)
        hl.addSpacing(16)

        self._agent_group = QButtonGroup(self)
        self._agent_group.setExclusive(True)
        self._agent_buttons: dict[str, QPushButton] = {}
        for agent in AGENTS:
            if agent.id == "auto":
                btn = QPushButton(f"{agent.icon}")
                btn.setToolTip(f"{agent.label} — routage auto")
            else:
                btn = QPushButton(agent.icon)
                btn.setToolTip(agent.label)
            btn.setCheckable(True)
            btn.setFixedSize(36, 36)
            btn.setObjectName("agent_chip")
            btn.clicked.connect(lambda checked, aid=agent.id: self._on_agent_chip(aid))
            self._agent_group.addButton(btn)
            self._agent_buttons[agent.id] = btn
            hl.addWidget(btn)
        self._agent_buttons["auto"].setChecked(True)

        hl.addStretch()

        self._btn_knowledge = QPushButton("🧠")
        self._btn_knowledge.setToolTip("Centre d'intelligence")
        self._btn_knowledge.setCheckable(True)
        self._btn_knowledge.setFixedSize(36, 36)
        self._btn_knowledge.clicked.connect(self._toggle_knowledge)
        hl.addWidget(self._btn_knowledge)

        auto_lbl = QLabel("Auto")
        auto_lbl.setStyleSheet("color:#8a8078;font-size:10px;")
        hl.addWidget(auto_lbl)
        self._auto_toggle = ToggleSwitch(False)
        self._auto_toggle.toggled.connect(self._on_autopilot)
        hl.addWidget(self._auto_toggle)

        self._mode_switch = ModeSwitch(MODE_NOVICE)
        self._mode_switch.mode_changed.connect(self._on_mode_switch)
        hl.addWidget(self._mode_switch)
        ml.addWidget(header)

        # ── Agents row (labels) ──
        agent_bar = QFrame()
        agent_bar.setFixedHeight(28)
        ab = QHBoxLayout(agent_bar)
        ab.setContentsMargins(20, 0, 20, 0)
        self._agent_label = QLabel("Agent : Ga-ia (auto)")
        self._agent_label.setStyleSheet("color:#8a8078;font-size:11px;")
        ab.addWidget(self._agent_label)
        ab.addStretch()
        ml.addWidget(agent_bar)

        # ── Chat scroll ──
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._chat_host = QWidget()
        self._chat_lay = QVBoxLayout(self._chat_host)
        self._chat_lay.setContentsMargins(12, 8, 12, 8)
        self._chat_lay.setSpacing(6)
        self._chat_lay.addStretch()
        self._scroll.setWidget(self._chat_host)
        ml.addWidget(self._scroll, 1)

        # ── Suggestions ──
        sug_row = QHBoxLayout()
        sug_row.setContentsMargins(20, 4, 20, 4)
        for s in (
            "Scanne le wifi",
            "Mon agenda",
            "Cherche dans le savoir",
            "Ajoute au savoir que…",
            "Diagnostic système",
        ):
            chip = QPushButton(s)
            chip.setObjectName("suggestion_chip")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.clicked.connect(lambda _, t=s: self._use_suggestion(t))
            sug_row.addWidget(chip)
        sug_row.addStretch()
        ml.addLayout(sug_row)

        # ── Input ──
        input_frame = QFrame()
        input_frame.setObjectName("minimal_input_bar")
        il = QHBoxLayout(input_frame)
        il.setContentsMargins(16, 12, 16, 16)
        self._input = QLineEdit()
        self._input.setPlaceholderText("Demandez n'importe quoi en langage courant…")
        self._input.returnPressed.connect(self._send)
        self._input.setMinimumHeight(44)
        il.addWidget(self._input, 1)
        self._send_btn = QPushButton("→")
        self._send_btn.setFixedSize(44, 44)
        self._send_btn.setObjectName("send_btn")
        self._send_btn.clicked.connect(self._send)
        il.addWidget(self._send_btn)
        ml.addWidget(input_frame)

        self._media = MediaBar()
        ml.addWidget(self._media)

        # ── Splitter main + knowledge ──
        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self._splitter.addWidget(main)
        self._knowledge = KnowledgeCenter()
        self._knowledge.setVisible(False)
        self._splitter.addWidget(self._knowledge)
        self._splitter.setStretchFactor(0, 1)
        self._splitter.setStretchFactor(1, 0)
        root.addWidget(self._splitter)

    def _on_agent_chip(self, agent_id: str) -> None:
        self._specialist_id = agent_id
        agent = get_agent(agent_id)
        self._agent.set_specialist(agent_id)
        self._agent_label.setText(f"Agent : {agent.label}" + (" (auto)" if agent_id == "auto" else ""))

    def _toggle_knowledge(self) -> None:
        self._knowledge_open = self._btn_knowledge.isChecked()
        self._knowledge.setVisible(self._knowledge_open)
        if self._knowledge_open:
            self._knowledge.refresh_stats()
            w = max(self.width(), 1100)
            self._splitter.setSizes([int(w * 0.62), int(w * 0.38)])
        else:
            self._splitter.setSizes([self.width(), 0])

    def _use_suggestion(self, text: str) -> None:
        self._input.setText(text)
        self._input.setFocus()
        if text.endswith("…"):
            self._input.setCursorPosition(len(text) - 1)
        else:
            self._send()

    def _add_bubble(self, role: str, text: str) -> None:
        self._chat_lay.insertWidget(self._chat_lay.count() - 1, MinimalBubble(role, text))
        QTimer.singleShot(50, self._scroll_to_end)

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
            self._add_bubble("thought", f"→ Agent {detected.icon} {detected.label}")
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
        cmd = "autopilot on" if on else "autopilot off"
        self._agent.process(cmd)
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
        if hasattr(self._media, "stop"):
            self._media.stop()

    def apply_theme(self) -> None:
        t = get_t()
        self.setStyleSheet(
            f"""
            QWidget#gaia_minimal_root, QWidget#gaia_minimal_main {{
                background: {t.get('bg', '#0c0a09')};
            }}
            QFrame#minimal_header {{
                background: {t.get('panel', '#141210')};
                border-bottom: 1px solid {t.get('line', '#2a2420')};
            }}
            QPushButton#agent_chip {{
                background: transparent;
                border: 1px solid {t.get('line', '#2a2420')};
                border-radius: 18px;
                font-size: 16px;
            }}
            QPushButton#agent_chip:checked {{
                background: {t.get('accent', '#c87840')}33;
                border-color: {t.get('accent', '#c87840')};
            }}
            QPushButton#suggestion_chip {{
                background: {t.get('panel2', '#1e1a18')};
                border: 1px solid {t.get('line', '#2a2420')};
                border-radius: 14px;
                padding: 4px 12px;
                color: {t.get('muted', '#8a8078')};
                font-size: 11px;
            }}
            QPushButton#suggestion_chip:hover {{
                border-color: {t.get('accent', '#c87840')};
                color: {t.get('ink', '#e8e0d8')};
            }}
            QFrame#minimal_input_bar {{
                background: {t.get('panel', '#141210')};
                border-top: 1px solid {t.get('line', '#2a2420')};
            }}
            QLineEdit {{
                background: {t.get('panel2', '#1e1a18')};
                border: 1px solid {t.get('line', '#2a2420')};
                border-radius: 22px;
                padding: 8px 18px;
                color: {t.get('ink', '#e8e0d8')};
                font-size: 14px;
            }}
            QPushButton#send_btn {{
                background: {t.get('accent', '#c87840')};
                border: none;
                border-radius: 22px;
                color: #0c0a09;
                font-size: 18px;
                font-weight: 700;
            }}
            QFrame#knowledge_center {{
                background: {t.get('panel', '#141210')};
                border-left: 1px solid {t.get('line', '#2a2420')};
            }}
            """
        )
