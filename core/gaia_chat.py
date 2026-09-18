"""GaiaChat — Panneau de conversation avec Ga-ia (agent ToolRegistry + Ollama).
Widget PyQt6 intégrable dans Gaia-Opal.
Dialogue NL + intents Autopilot/ADHD/skills + outils du cluster.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

HERE = Path(__file__).resolve().parent

USER_COLOR = "#3b82f6"
AGENT_COLOR = "#a8ffd0"
TOOL_COLOR = "#d4a853"
ERROR_COLOR = "#cf6b5a"

# Intent → Opal app_id (délégué à core.agents.routing)
from core.agents.routing import app_hints as _app_hints_list

_APP_HINTS = _app_hints_list()

_ADHD_MODE = False


def set_adhd_mode(on: bool) -> None:
    global _ADHD_MODE
    _ADHD_MODE = bool(on)


def get_adhd_mode() -> bool:
    return _ADHD_MODE



class ChatMessage:
    def __init__(self, role, content, timestamp=None):
        self.role = role
        self.content = content
        self.timestamp = timestamp or datetime.now().strftime("%H:%M:%S")


class MessageBubble(QFrame):
    def __init__(self, msg: ChatMessage, parent=None):
        super().__init__(parent)
        self.msg = msg
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(2)
        header = QHBoxLayout()
        role_label = QLabel({
            "user": "Toi",
            "agent": "Ga-ia",
            "tool": "Outil",
            "error": "Erreur",
        }.get(msg.role, msg.role))
        role_label.setStyleSheet(f"font-size:10px; font-weight:600; color:{self._color()};")
        header.addWidget(role_label)
        time_label = QLabel(msg.timestamp)
        time_label.setObjectName("muted")
        time_label.setStyleSheet("font-size:8px;")
        header.addWidget(time_label)
        header.addStretch()
        layout.addLayout(header)
        content = QLabel(msg.content)
        content.setWordWrap(True)
        content.setMaximumWidth(520)
        content.setStyleSheet(f"font-size:11px; color:{self._text_color()};")
        layout.addWidget(content)
        self.setStyleSheet(
            f"MessageBubble {{ background:{self._bg_color()}; border-radius:10px; margin:2px 8px; }}"
        )

    def _color(self):
        return {"user": USER_COLOR, "agent": AGENT_COLOR, "tool": TOOL_COLOR, "error": ERROR_COLOR}.get(
            self.msg.role, "#e7e5e4"
        )

    def _bg_color(self):
        return {"user": "#292524", "agent": "#171412", "tool": "#1a1a20", "error": "#2a1820"}.get(
            self.msg.role, "#141a20"
        )

    def _text_color(self):
        return self._color() if self.msg.role == "agent" else "#e7e5e4"


class GaiaAgent:
    """Agent conversationnel : ToolRegistry + Ollama (fallback mots-clés)."""

    def __init__(self, model: str | None = None):
        if model is None:
            try:
                from core.models_config import default_model
                model = default_model(online=False)
            except Exception:
                try:
                    from core.gaia_common import CHAT_MODEL_DEFAULT, cfg
                    model = cfg("chat_model", CHAT_MODEL_DEFAULT)
                except Exception:
                    model = "hf.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF:Q4_K_M"
        self._registry = None
        self.model = model
        self.last_app_id = None
        self.last_tool_results: list[dict] = []
        self._specialist_id = "auto"
        self._load_tools()

    def set_specialist(self, agent_id: str) -> None:
        self._specialist_id = str(agent_id or "auto")

    def set_model(self, model: str) -> None:
        self.model = model

    def _load_tools(self):
        try:
            from kernel.tool import get_tool_registry

            self._registry = get_tool_registry()
        except Exception:
            self._registry = None

    @property
    def registry(self):
        if self._registry is None:
            self._load_tools()
        return self._registry

    def process(self, user_input: str) -> str:
        self.last_app_id = None
        self.last_tool_results = []
        if not user_input.strip():
            return "Dis-moi ce que tu veux faire."
        text = user_input.strip()
        low = text.lower()

        # ── Savoir / centre d'intelligence (langage courant) ──
        know_reply = self._try_knowledge_nl(text, low)
        if know_reply:
            return know_reply

        if low in ("help", "aide", "?"):
            return self._cmd_help()
        if low in ("intents", "intentions", "modules nl"):
            try:
                from core.nl_intents import list_intents_summary
                return list_intents_summary()
            except Exception as e:
                return f"Intentions : {e}"
        if low in ("tools", "outils") or low.startswith("tool "):
            return self._cmd_list_tools(low)
        if low in ("skills", "skill") or low.startswith("skill "):
            return self._cmd_skills(low)
        if low in ("adhd on", "adhd", "i-have-adhd"):
            set_adhd_mode(True)
            self.last_app_id = "skills"
            return "ADHD mode ON — action d'abord, étapes numérotées."
        if low in ("adhd off", "stop adhd mode", "normal mode"):
            set_adhd_mode(False)
            return "ADHD mode OFF."
        if low.startswith("autopilot "):
            return self._cmd_autopilot(low)
        if low.startswith("goal "):
            goal = text[5:].strip()
            try:
                from core.nl_intents import resolve_goal
                direct = resolve_goal(goal)
                if direct and direct.get("ok"):
                    self.last_app_id = direct.get("app_id") or "autopilot"
                    return direct.get("message") or f"Goal OK: {goal}"
                from core import autopilot as ap
                res = ap.enqueue_goal(goal)
                self.last_app_id = "autopilot"
                return f"Goal enqueue: {res.get('goal', res)}"
            except Exception as e:
                return f"Goal erreur: {e}"

        # Intentions NL → outils (21 modules)
        try:
            from core.nl_intents import try_nl_intent
            intent_res = try_nl_intent(text)
            if intent_res:
                self.last_app_id = intent_res.app_id
                return intent_res.message
        except Exception:
            pass

        # Agent spécialisé : prioriser le domaine détecté
        try:
            from core.agents import detect_agent, resolve_app_id

            agent = detect_agent(text, self._specialist_id)
            resolved = resolve_app_id(text, self._specialist_id)
            if resolved:
                self.last_app_id = resolved
            elif agent.id != "auto" and agent.app_ids:
                self.last_app_id = agent.app_ids[0]
        except Exception:
            pass

        if text.startswith("!") or "exécute " in low or "lance " in low:
            return self._cmd_call_tool(text)
        if low in ("status", "état", "etat", "cluster"):
            self.last_app_id = "health"
            return self._cmd_status()

        # Intent → tool + open app
        for keys, app_id in _APP_HINTS:
            if any(k in low for k in keys):
                self.last_app_id = app_id
                break

        # Agent Skills match (SKILL.md)
        skill_hint = self._match_skill_hint(text)
        if get_adhd_mode() and not skill_hint:
            skill_hint = "i-have-adhd"

        if any(k in low for k in ("scan wifi", "wifi", "réseau", "reseau")) and self.registry:
            res = self.registry.call("wifi_scan") if self.registry.get("wifi_scan") else self.registry.call("wifi_networks")
            self.last_app_id = "network"
            prefix = f"[skill:{skill_hint}] " if skill_hint else ""
            if res.get("ok"):
                nets = res.get("networks") or res.get("result") or []
                if isinstance(nets, dict):
                    nets = nets.get("networks", [])
                count = len(nets) if isinstance(nets, list) else res.get("count", "?")
                return f"{prefix}Scan Wi-Fi OK — {count} réseaux. J'ouvre l'app Réseau."
            return f"{prefix}Scan Wi-Fi : {res.get('error', 'échec')}"

        if "agenda" in low and self.registry:
            self.last_app_id = "agenda"
            res = self.registry.call("agenda_list")
            if res.get("ok"):
                items = res.get("result") or res.get("agenda") or []
                if isinstance(items, dict):
                    items = items.get("agenda", [])
                return f"Agenda : {len(items) if isinstance(items, list) else '?'} entrées. Ouverture app Agenda."

        # Ollama NL (si dispo) — injecte skill matchée dans le système
        ollama_reply = self._ollama_chat(text, skill_name=skill_hint)
        if ollama_reply:
            return ollama_reply

        if skill_hint:
            body = ""
            try:
                from core.skills import load_skill_body
                body = load_skill_body(skill_hint)[:600]
            except Exception:
                pass
            return f"Skill « {skill_hint} » pertinente.\n\n{body or self._cmd_help()}"

        return self._cmd_help()

    def _try_knowledge_nl(self, text: str, low: str) -> str | None:
        """Routes savoir : mémoriser, ajouter, chercher, indexer."""
        try:
            from core import knowledge as kn
        except Exception:
            return None
        self.last_app_id = "knowledge"

        if any(p in low for p in ("indexe le savoir", "indexe tout", "reindexe le savoir", "chunk")):
            res = kn.chunk_and_index()
            return res.get("message", "Indexation terminée.")

        if low.startswith(("cherche dans le savoir", "cherche dans mes connaissances", "question savoir")):
            q = text.split(" ", 3)[-1] if " " in text else text
            for prefix in ("cherche dans le savoir", "cherche dans mes connaissances", "question savoir"):
                if low.startswith(prefix):
                    q = text[len(prefix):].strip(" :—-.")
                    break
            return kn.format_hits_for_chat(kn.search_all(q))

        if any(low.startswith(p) for p in (
            "ajoute au savoir", "ajoute dans le savoir", "apprends que",
            "retiens que", "mémorise que", "memorise que", "souviens-toi",
        )):
            fact = text
            for prefix in (
                "ajoute au savoir que", "ajoute au savoir", "ajoute dans le savoir que",
                "apprends que", "retiens que", "mémorise que", "memorise que",
                "souviens-toi que", "souviens toi que",
            ):
                if low.startswith(prefix):
                    fact = text[len(prefix):].strip(" :—-.")
                    break
            res = kn.add_knowledge(fact)
            return res.get("message", "Ajouté au savoir.")

        if low in ("état du savoir", "etat du savoir", "stats savoir", "savoir gaia"):
            st = kn.status()
            return (
                f"**Centre d'intelligence**\n"
                f"• Faits : {st.get('facts', 0)}\n"
                f"• Docs indexés : {st.get('docs_indexed', 0)}\n"
                f"• Vault : {st.get('vault_chunks', 0)} chunks\n"
                f"• Ingest : {st.get('ingest_files', 0)} fichier(s)"
            )

        if "cherche dans" in low and any(w in low for w in ("savoir", "connaissance", "mémoire", "memoire")):
            q = re.sub(r".*cherche dans (?:le |mes )?(?:savoir|connaissances?|mémoire|memoire)\s*", "", text, flags=re.I).strip()
            if q:
                return kn.format_hits_for_chat(kn.search_all(q))

        return None

    def _match_skill_hint(self, text: str) -> str | None:
        try:
            from core.skills import match_skills
            res = match_skills(text, limit=1)
            hits = res.get("hits") or []
            if hits:
                # Open related app if metadata has app=
                # (stored as flat string in our lite parser — skip)
                return hits[0].get("name")
        except Exception:
            pass
        return None

    def _cmd_skills(self, text: str) -> str:
        try:
            from core.skills import list_skills, get_skill, match_skills
        except Exception as e:
            return f"Skills indisponibles: {e}"
        parts = text.split(maxsplit=1)
        if len(parts) > 1 and parts[0] in ("skill", "skills"):
            q = parts[1].strip()
            if q.startswith("get ") or " " not in q:
                name = q.replace("get ", "").strip()
                one = get_skill(name)
                if one.get("ok"):
                    return f"**{one['name']}** — {one.get('description')}\n\n{(one.get('body') or '')[:800]}"
                matched = match_skills(q, limit=5)
                lines = [f"Skills pour «{q}» :"]
                for h in matched.get("hits") or []:
                    lines.append(f"• `{h['name']}` — {h.get('description', '')[:80]}")
                return "\n".join(lines) if matched.get("count") else f"Aucune skill pour «{q}»"
        res = list_skills()
        lines = [f"**Skills** ({res.get('count', 0)}) — format Agent Skills SKILL.md :"]
        for s in res.get("skills") or []:
            lines.append(f"• `{s['name']}` — {s.get('description', '')[:90]}")
        lines.append("\n💡 `skill <nom>` ou `skills wifi`")
        return "\n".join(lines)

    def _ollama_chat(self, text: str, skill_name: str | None = None) -> str | None:
        try:
            import gaia_common as gc
        except Exception:
            try:
                from core import gaia_common as gc
            except Exception:
                return None
        try:
            from core.function_calling import fc_system_prompt, run_function_calling
            from core.agents import detect_agent, get_agent, system_prefix

            agent = detect_agent(text, self._specialist_id)
            tools_hint = ""
            if self.registry:
                sample = []
                try:
                    for name in ("wifi_scan", "agenda_list", "docs_query", "diagnose", "generate", "speak"):
                        if self.registry.get(name):
                            sample.append(name)
                except Exception:
                    pass
                tools_hint = (
                    f"Outils locaux (~{self.registry.count()}). Exemples : "
                    f"{', '.join(sample) or 'wifi_scan, agenda_list, docs_query'}."
                )
            skill_block = ""
            if skill_name:
                try:
                    from core.skills import load_skill_body
                    body = load_skill_body(skill_name)[:900]
                    if body:
                        skill_block = f"\nSkill active «{skill_name}»:\n{body}\n"
                except Exception:
                    skill_block = f"\nSkill active: {skill_name}\n"
            adhd_block = ""
            if get_adhd_mode() and skill_name != "i-have-adhd":
                try:
                    from core.skills import load_skill_body
                    adhd_block = "\n" + (load_skill_body("i-have-adhd") or "")[:500]
                except Exception:
                    adhd_block = "\nADHD: action first, numbered steps, no preamble.\n"
            know_block = ""
            try:
                from core.knowledge import context_for_llm
                know_block = context_for_llm(text, top_k=3)
                if know_block:
                    know_block = "\n" + know_block + "\n"
            except Exception:
                pass
            trust_note = (
                "Autopilot peut être ON. Le chat interactif reste Trust=0 pour force/confirm_send."
            )
            sys_content = (
                system_prefix(agent, f"{tools_hint}{skill_block}{adhd_block}{know_block} {trust_note}")
                + "\n" + fc_system_prompt()
            )
            messages = [
                {"role": "system", "content": sys_content},
                {"role": "user", "content": text},
            ]
            out = gc.ollama_chat(messages, model=self.model, timeout=30)
            raw_content = None
            if isinstance(out, dict):
                if out.get("error"):
                    return None
                choices = out.get("choices") or []
                if choices:
                    msg = choices[0].get("message") or {}
                    raw_content = msg.get("content")
                if not raw_content and out.get("message"):
                    raw_content = str(out["message"])
                if not raw_content and out.get("response"):
                    raw_content = str(out["response"])
            elif isinstance(out, str) and out.strip():
                raw_content = out

            if raw_content and self.registry:
                clean, tool_results = run_function_calling(str(raw_content), self.registry)
                if tool_results:
                    self.last_tool_results = tool_results
                    if agent.app_ids:
                        self.last_app_id = agent.app_ids[0]
                lines = []
                if clean:
                    lines.append(clean)
                for tr in tool_results[:4]:
                    res = tr.get("result", {})
                    if isinstance(res, dict) and res.get("ok") is False:
                        lines.append(f"⚠ {tr.get('name')}: {res.get('error', 'échec')}")
                    elif res:
                        snippet = json.dumps(res, ensure_ascii=False)[:280] if isinstance(res, dict) else str(res)[:280]
                        lines.append(f"✓ {tr.get('name')}: {snippet}")
                if lines:
                    return "\n".join(lines)
            if raw_content:
                return str(raw_content)
        except Exception:
            return None
        return None

    def _cmd_autopilot(self, low: str) -> str:
        self.last_app_id = "autopilot"
        try:
            from core import autopilot as ap
        except Exception as e:
            return f"Autopilot indisponible: {e}"
        if low.endswith(" on"):
            res = ap.enable(15)
            if not res.get("ok") or not res.get("effective_enabled"):
                return (
                    f"Autopilot NON activé — {res.get('error') or res.get('code') or 'kill-switch'} "
                    f"(effective={res.get('effective_enabled')}). "
                    "Vérifie GAIA_AUTOPILOT et kill-switch."
                )
            try:
                from modules.agent_loop import start_autonomy_thread
                start_autonomy_thread("head")
            except Exception:
                pass
            return "Autopilot ON (policy=autonomous). Kill-switch: autopilot kill / GAIA_AUTOPILOT=0"
        if low.endswith(" off"):
            ap.disable()
            return "Autopilot OFF — Trust=0 interactif rétabli."
        if low.endswith(" kill"):
            ap.kill_switch(True)
            return "Kill-switch engagé — Autopilot forcé OFF."
        st = ap.status()
        return f"Autopilot effective={st.get('effective_enabled')} queue={st.get('queue_len')} policy={st.get('policy')}"

    def _cmd_help(self) -> str:
        n = self._count_tools()
        return (
            "Ga-ia — commandes\n"
            "• tools — lister les outils\n"
            "• skills — lister les skills SKILL.md\n"
            "• adhd on/off — style ADHD\n"
            "• autopilot on/off/kill — autonomie\n"
            "• goal <texte> — enqueue Autopilot (ou exécution directe si intent clair)\n"
            "• intentions — liste des demandes NL par module\n"
            "• génère une image de … / scan wifi / mon agenda — langage courant\n"
            "• ajoute au savoir que … / cherche dans le savoir … — centre d'intelligence\n"
            "• agents : savoir, création, système, vision, quotidien, ops (chips UI)\n"
            "• !wifi_scan — executer un outil\n"
            "• cluster / status — topo RJ45 2 noeuds\n"
            "• scan wifi / agenda / mail — intent + ouverture app\n"
            f"• modele Ollama: {self.model}\n"
            f"• registre: {n} outils | ADHD={'ON' if get_adhd_mode() else 'OFF'}"
        )

    def _cmd_list_tools(self, text: str) -> str:
        if self.registry is None:
            return "ToolRegistry indisponible"
        parts = text.split()
        if len(parts) > 1:
            results = self.registry.find(parts[-1])
            lines = [f"{len(results)} outils pour «{parts[-1]}» :"]
            for t in results[:20]:
                d = t.to_dict() if hasattr(t, "to_dict") else t
                lines.append(f"• {d.get('name')} — {d.get('description', '')[:60]}")
            return "\n".join(lines)
        cats = self.registry.list_by_category()
        lines = [f"ToolRegistry — {self._count_tools()} outils, {len(cats)} categories :"]
        for cat, tools_list in sorted(cats.items())[:12]:
            names = ", ".join(t.get("name", "?") for t in tools_list[:4])
            lines.append(f"[{cat}] ({len(tools_list)}) → {names}")
        return "\n".join(lines)

    def _cmd_call_tool(self, text: str) -> str:
        if self.registry is None:
            return "ToolRegistry indisponible"
        clean = text.lstrip("!").strip()
        # strip prefixes
        for prefix in ("exécute ", "execute ", "lance "):
            if clean.lower().startswith(prefix):
                clean = clean[len(prefix):]
                break
        parts = clean.split()
        if not parts:
            return "Usage: !nom_outil arg=val"
        tool_name = parts[0]
        kwargs = {}
        for p in parts[1:]:
            if "=" in p:
                k, v = p.split("=", 1)
                kwargs[k.strip()] = v.strip()
        # Trust=0: refuse ANY force / confirm_send depuis le chat brut
        # (y compris force=false — string non vide = vérité côté PowerShell/BT)
        if tool_name in ("confirm_send", "mail_confirm_send", "delete_message"):
            return "Refusé : confirm/delete uniquement via UI dédiée (Trust=0)."
        if "force" in kwargs:
            return "Refusé : paramètre force interdit depuis le chat (Trust=0)."
        result = self.registry.call(tool_name, **kwargs)
        if result.get("ok"):
            data = {k: v for k, v in result.items() if k != "ok"}
            return f"{tool_name} OK\n{json.dumps(data, ensure_ascii=False, default=str)[:500]}"
        return f"Erreur: {result.get('error', '?')}"

    def _cmd_status(self) -> str:
        try:
            from kernel.node import get_node_registry

            st = get_node_registry().status()
            lines = [
                "Cluster Gaia-OS (RJ45, 2 noeuds)",
                f"• Online: {st.get('online')}/{st.get('nodes')}",
                f"• Gateway: {st.get('gateway')}  link={st.get('link_policy')}",
            ]
            for n in st.get("list") or []:
                lines.append(f"• {n.get('name')} {n.get('ip')} [{n.get('role')}] state={n.get('state')}")
            if self.registry:
                lines.append(f"• Tools: {self.registry.count()}")
            return "\n".join(lines)
        except Exception as e:
            return f"Status indisponible: {e}"

    def _count_tools(self) -> int:
        return self.registry.count() if self.registry else 0

    def _count_categories(self) -> int:
        return len(self.registry.list_by_category()) if self.registry else 0


class GaiaChatPanel(QWidget):
    """Panneau de chat complet avec Ga-ia."""

    send_requested = pyqtSignal(str)
    open_app_requested = pyqtSignal(str)
    preview_requested = pyqtSignal(str)

    def __init__(self, parent=None, *, embedded: bool = False):
        super().__init__(parent)
        self._embedded = embedded
        self._agent = GaiaAgent()
        self._messages = []
        self._init_ui()
        self._add_message(
            ChatMessage(
                "agent",
                "Bonjour — Ga-ia pret.\n"
                f"{self._agent._count_tools()} outils · topo RJ45 10.0.0.1↔10.0.0.2\n"
                "Essaie: `scan wifi`, `cluster`, `tools`, ou une question NL (Ollama).",
            )
        )

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        self._toolbar = header
        header.setObjectName("chat_toolbar")
        header_layout = QHBoxLayout(header)
        from ui.pill_metrics import apply_composer_layout, apply_toolbar_layout
        from ui.ui_typography import chrome_font, organic_family_css

        apply_toolbar_layout(header)
        fam = organic_family_css()
        header_title = QLabel("Modèle" if self._embedded else "Chat avec Ga-ia")
        header_title.setObjectName("title")
        header_title.setFont(chrome_font(11, weight=QFont.Weight.DemiBold))
        header_title.setStyleSheet(f"font-family:{fam};")
        header_layout.addWidget(header_title)
        self._model_selector = QComboBox()
        self._model_selector.setObjectName("agent_combo")
        self._model_selector.setMinimumWidth(220)
        self._model_selector.setFont(chrome_font(9))
        # NORME 33dbaa8: source unique core.models_config (pas de liste en dur).
        try:
            from core.models_config import default_model, list_models

            _models = list_models(online=False)
            _ids = [m["id"] for m in _models]
            _default = default_model(online=False)
            if not _ids:
                _ids = [_default]
        except Exception:
            from core.gaia_common import CHAT_MODEL_DEFAULT, cfg
            _default = cfg("chat_model", CHAT_MODEL_DEFAULT)
            _ids = [_default]
        self._model_selector.addItems(_ids)
        if _default in _ids:
            self._model_selector.setCurrentText(_default)
        self._model_selector.currentTextChanged.connect(self._agent.set_model)
        header_layout.addWidget(self._model_selector)
        self._ollama_status = QLabel("")
        self._ollama_status.setObjectName("chat_ollama_status")
        self._ollama_status.setWordWrap(True)
        self._apply_ollama_probe()
        header_layout.addWidget(self._ollama_status, 1)
        header_layout.addStretch()
        layout.addWidget(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._message_container = QWidget()
        self._message_layout = QVBoxLayout(self._message_container)
        self._message_layout.setContentsMargins(8, 8, 8, 8)
        self._message_layout.addStretch()
        scroll.setWidget(self._message_container)
        layout.addWidget(scroll, 1)

        input_bar = QFrame()
        input_bar.setObjectName("minimal_composer")
        input_layout = QHBoxLayout(input_bar)
        apply_composer_layout(input_bar)
        self._input = QLineEdit()
        self._input.setObjectName("minimal_input")
        self._input.setPlaceholderText("Demande à Ga-ia…")
        self._input.setMinimumHeight(38)
        self._input.setFont(chrome_font(10))
        self._input.returnPressed.connect(self._send_message)
        input_layout.addWidget(self._input, 1)
        from ui.amber_glass_pill import make_send_button

        self._send_btn = make_send_button(size=38, relief=1.32)
        self._send_btn.clicked.connect(self._send_message)
        input_layout.addWidget(self._send_btn)
        try:
            from ui.trust_controls import make_trust_chat_button
            self._trust_btn = make_trust_chat_button(self)
            input_layout.addWidget(self._trust_btn)
        except Exception:
            self._trust_btn = None
        layout.addWidget(input_bar)

        if self._embedded:
            self._toolbar.setVisible(False)

    def set_toolbar_visible(self, visible: bool) -> None:
        """Affiche/masque la barre modèle (évite double chrome avec le shell)."""
        self._toolbar.setVisible(visible)

    def _apply_ollama_probe(self) -> None:
        """Même probe /api/tags que le rail ÉTAT LIVE."""
        try:
            from core.live_status import probe_ollama

            snap = probe_ollama(timeout=1.2)
        except Exception as exc:
            self._ollama_status.setText("Ollama hors ligne")
            self._ollama_status.setToolTip(str(exc))
            return
        if snap.get("ok") is True:
            n = len(snap.get("models") or [])
            self._ollama_status.setText(f"Ollama — En ligne · {n} modèle(s)")
            self._ollama_status.setStyleSheet("color:#34d399; font-size:11px;")
        else:
            self._ollama_status.setText("Ollama — Hors ligne")
            self._ollama_status.setToolTip(snap.get("error") or "")
            self._ollama_status.setStyleSheet("color:#f87171; font-size:11px;")

    def _add_message(self, msg: ChatMessage):
        self._messages.append(msg)
        self._message_layout.insertWidget(self._message_layout.count() - 1, MessageBubble(msg))
        QTimer.singleShot(50, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        scroll_area = self.findChild(QScrollArea)
        if scroll_area:
            bar = scroll_area.verticalScrollBar()
            bar.setValue(bar.maximum())

    def _send_message(self):
        text = self._input.text().strip()
        if not text:
            return
        self._input.clear()
        self._add_message(ChatMessage("user", text))
        self.send_requested.emit(text)
        QTimer.singleShot(80, lambda: self._process(text))

    def _process(self, text: str):
        try:
            self._agent.set_model(self._model_selector.currentText())
            response = self._agent.process(text)
            self._add_message(ChatMessage("agent", response))
            self.preview_requested.emit(response[:400])
            if self._agent.last_app_id:
                self.open_app_requested.emit(self._agent.last_app_id)
        except Exception as e:
            from core.ui_text import format_status_line

            self._add_message(ChatMessage("error", format_status_line(e)))
