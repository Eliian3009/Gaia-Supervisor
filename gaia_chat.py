"""GaiaChat — Panneau de conversation avec Ga-ia (agent ToolRegistry).
Widget PyQt6 intégrable dans Gaia-Opal.
Permet de dialoguer en langage naturel avec les 133 outils du cluster.
"""
import sys, os, json, re, threading
from pathlib import Path
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit,
    QPushButton, QLabel, QScrollArea, QFrame, QSizePolicy,
    QComboBox
)
from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QTextCursor, QTextCharFormat

HERE = Path(__file__).resolve().parent

# Couleurs par défaut (surchargées par le thème)
USER_COLOR = "#3b82f6"
AGENT_COLOR = "#a8ffd0"
TOOL_COLOR = "#d4a853"
ERROR_COLOR = "#cf6b5a"

# ====================================================================
# Modèle de message
# ====================================================================
class ChatMessage:
    def __init__(self, role, content, timestamp=None):
        self.role = role  # "user", "agent", "tool", "error"
        self.content = content
        self.timestamp = timestamp or datetime.now().strftime("%H:%M:%S")

# ====================================================================
# Widget d'affichage d'un message
# ====================================================================
class MessageBubble(QFrame):
    """Bulle de message unique (formatée joliment)."""
    def __init__(self, msg: ChatMessage, parent=None):
        super().__init__(parent)
        self.msg = msg
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(2)

        # En-tête : rôle + heure
        header = QHBoxLayout()
        header.setSpacing(6)
        role_label = QLabel({
            "user": "👤 Toi",
            "agent": "🧊 Ga-ia",
            "tool": "🔧 Outil",
            "error": "⚠ Erreur"
        }.get(msg.role, msg.role))
        role_label.setObjectName("muted")
        role_label.setStyleSheet(f"font-size:10px; font-weight:600; color:{self._color()};")
        header.addWidget(role_label)

        time_label = QLabel(msg.timestamp)
        time_label.setObjectName("muted")
        time_label.setStyleSheet("font-size:8px;")
        header.addWidget(time_label)
        header.addStretch()
        layout.addLayout(header)

        # Contenu
        content = QLabel(msg.content)
        content.setWordWrap(True)
        content.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        content.setStyleSheet(f"font-size:11px; line-height:1.4; color:{self._text_color()};")
        content.setMaximumWidth(500)
        layout.addWidget(content)

        self.setStyleSheet(f"""
            MessageBubble {{
                background: {self._bg_color()};
                border-radius: 10px;
                margin: 2px 8px;
            }}
        """)

    def _color(self):
        return {
            "user": USER_COLOR,
            "agent": AGENT_COLOR,
            "tool": TOOL_COLOR,
            "error": ERROR_COLOR,
        }.get(self.msg.role, "#e7e5e4")

    def _bg_color(self):
        return {
            "user": "#292524",
            "agent": "#171412",
            "tool": "#1a1a20",
            "error": "#2a1820",
        }.get(self.msg.role, "#141a20")

    def _text_color(self):
        return self._color() if self.msg.role in ("agent",) else "#e7e5e4"

# ====================================================================
# Agent Ga-ia (logique conversationnelle + ToolRegistry)
# ====================================================================
class GaiaAgent:
    """Agent conversationnel Ga-ia — connecté au ToolRegistry.
    Fonctionne sans LLM backend : parsing par mots-clés pour démo.
    (remplaçable par Ollama plus tard)
    """
    def __init__(self):
        self._registry = None
        self._load_tools()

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
        """Traite l'entrée utilisateur et retourne une réponse."""
        if not user_input.strip():
            return "Dis-moi ce que tu veux faire !"

        text = user_input.strip().lower()

        # === Commandes explicites ===
        if text in ("help", "aide", "?"):
            return self._cmd_help()

        if text == "tools" or text.startswith("tool ") or text == "outils":
            return self._cmd_list_tools(text)

        if text.startswith("!") or "exécute " in text or "lance " in text:
            return self._cmd_call_tool(user_input)

        if text in ("status", "état", "cluster"):
            return self._cmd_status()

        if text in ("thèmes", "themes", "theme"):
            return self._cmd_themes()

        # === Tentative de compréhension naturelle ===
        for keyword, intent in [
            ("cluster", "status"),
            ("santé", "health"),
            ("réseau", "network"),
            ("scan", "network"),
            ("outil", "tools"),
            ("contenu", "tools"),
            ("disponible", "tools"),
            ("aide", "help"),
            ("création 3d", "3d"),
            ("imprimante", "3d"),
            ("email", "email"),
            ("courriel", "email"),
            ("agenda", "agenda"),
            ("rappel", "agenda"),
            ("rendez-vous", "agenda"),
        ]:
            if keyword in text:
                intent_fn = getattr(self, f"_intent_{intent}", None)
                if intent_fn:
                    return intent_fn()

        # Réponse générique
        return self._cmd_help()

    def _cmd_help(self) -> str:
        lines = [
            "**🧊 Ga-ia — Commandes disponibles**\n",
            "• `tools` — Lister tous les outils disponibles",
            "• `tool <nom>` — Détail d'un outil",
            "• `cluster` / `status` — État du cluster",
            "• `réseau` / `scan` — Scanner le réseau",
            "• `aide` / `help` — Cette aide",
            "• `agenda` — Voir l'agenda",
            "• `email` / `courriel` — Gérer les emails",
            "• `thèmes` / `themes` — Changer le thème",
            "• `!<outil> <args>` — Exécuter un outil directement",
            "\n💡 Ex: `!save_credentials email=julien@test.com`",
            f"\n📦 **{self._count_tools()} outils** dans le registre ({self._count_categories()} catégories)",
        ]
        return "\n".join(lines)

    def _cmd_list_tools(self, text: str) -> str:
        if self.registry is None:
            return "⚠ ToolRegistry non disponible"

        # Filtrer par mot-clé
        parts = text.split()
        if len(parts) > 1:
            query = parts[-1]
            results = self.registry.find(query)
            if not results:
                return f"🔍 Aucun outil trouvé pour '{query}'"
            lines = [f"**🔍 {len(results)} outils pour «{query}» :**\n"]
            for t in results:
                if hasattr(t, 'to_dict'):
                    d = t.to_dict()
                else:
                    d = t if isinstance(t, dict) else {"name": str(t)}
                name = d.get("name", "?")
                desc = d.get("description", "")[:80]
                cat = d.get("category", "")
                lines.append(f"• `{name}` [{cat}] — {desc}")
            return "\n".join(lines)

        # Liste par catégories
        cats = self.registry.list_by_category()
        lines = [f"**📦 ToolRegistry — {self._count_tools()} outils, {len(cats)} catégories :**\n"]
        for cat, tools_list in sorted(cats.items()):
            names = ", ".join(t.get("name", "?") for t in tools_list[:5])
            if len(tools_list) > 5:
                names += f" … +{len(tools_list)-5}"
            lines.append(f"**[{cat}]** ({len(tools_list)}) → {names}")
        return "\n".join(lines)

    def _cmd_call_tool(self, text: str) -> str:
        """Exécute un outil du registre."""
        if self.registry is None:
            return "⚠ ToolRegistry non disponible"

        # Format: !tool_name arg1=val1 arg2=val2
        clean = text.lstrip("!").strip()
        parts = clean.split()
        if not parts:
            return "Utilisation: `!nom_outil arg1=val1`"
        tool_name = parts[0].lower()
        kwargs = {}
        for p in parts[1:]:
            if "=" in p:
                k, v = p.split("=", 1)
                kwargs[k.strip()] = v.strip()

        result = self.registry.call(tool_name, **kwargs)
        try:
            from apps.base import format_user_detail, format_user_result

            if result.get("ok"):
                detail = format_user_detail(result)
                return f"**✅ {tool_name}**\n{detail}"
            summary = format_user_result(result)
            similar = self.registry.find(tool_name)
            tip = ""
            if similar:
                names = [
                    s.get("name", "?") if isinstance(s, dict) else (s.name if hasattr(s, "name") else "?")
                    for s in similar[:3]
                ]
                tip = f"\n💡 Outils similaires : `{'`, `'.join(names)}`"
            return f"⚠ **{summary}**{tip}"
        except Exception:
            if result.get("ok"):
                data = {k: v for k, v in result.items() if k != "ok"}
                if data:
                    return f"**✅ {tool_name} OK :**\n```json\n{json.dumps(data, indent=2, ensure_ascii=False)[:500]}\n```"
                return f"**✅ {tool_name} exécuté avec succès**"
            error = result.get("error", "erreur inconnue")
            return f"⚠ **{error}**"

    def _cmd_status(self) -> str:
        if self.registry is None:
            return "⚠ ToolRegistry non disponible"
        s = self.registry.status()
        cats_str = ", ".join(f"{c}:{n}" for c, n in sorted(s.get("categories", {}).items()))
        return (
            f"**🌐 Cluster Gaia-OS**\n\n"
            f"• **Nœuds :** 3 (VM 10.0.0.10 · PC 10.0.0.1 · Mini-PC 10.0.0.2)\n"
            f"• **ToolRegistry :** {s.get('total', 0)} outils\n"
            f"• **Catégories :** {cats_str}\n"
            f"• **État :** 🟢 Opérationnel"
        )

    def _cmd_themes(self) -> str:
        return (
            "**🎨 Thèmes disponibles :**\n"
            "• **Claude Sepia** — Brun chaud, bleu doux\n"
            "• **Gaia Crystal** — Bleu profond, vert crystalin\n"
            "• **Ga-ia Violet** — Violet profond, mauve\n\n"
            "💡 Clique sur le bouton **Thème** dans la sidebar pour changer"
        )

    def _intent_status(self):
        return self._cmd_status()

    def _intent_health(self):
        if self.registry is None:
            return "⚠ ToolRegistry non disponible"
        s = self.registry.status()
        return (
            f"**💚 Santé du système :**\n"
            f"• {s.get('total', 0)} outils enregistrés\n"
            f"• {len(s.get('categories', {}))} catégories actives\n"
            f"• Nœud local : 🟢 opérationnel"
        )

    def _intent_network(self):
        return (
            "**🌐 Réseau :**\n"
            "• PC Puissance : 10.0.0.1/24\n"
            "• VM Gaia-OS : 10.0.0.10/24\n"
            "• Mini-PC : 10.0.0.2/24\n"
            "• Lien : RJ45 direct (Realtek 2.5GbE)"
        )

    def _intent_3d(self):
        return (
            "**🧊 Création 3D :**\n"
            "• Outil : `gaia_3d` dans la catégorie [3d]\n"
            "• Format : STL via CadQuery\n"
            "• Commande : `!cadquery prompt=...`\n"
            "• Preview : panneau cube ou preview droite"
        )

    def _intent_email(self):
        return (
            "**✉ Courriel :**\n"
            "• Gmail : julien.dlh@gmail.com (OAuth QR)\n"
            "• Live : julien.dlh@live.fr (app-password)\n"
            "• Commande : `!send_email ...` ou voir le module Courriel"
        )

    def _intent_agenda(self):
        return (
            "**📋 Agenda :**\n"
            "• Module : daily_agent\n"
            "• Fichier : D:\\Gaia\\agenda\\\n"
            "• Commande : `!daily_agent` pour voir les entrées\n"
            "• Planning : rendez-vous, rappels, tâches"
        )

    def _count_tools(self) -> int:
        if self.registry is None:
            return 0
        return self.registry.count()

    def _count_categories(self) -> int:
        if self.registry is None:
            return 0
        return len(self.registry.list_by_category())

# ====================================================================
# Chat Widget complet
# ====================================================================
class GaiaChatPanel(QWidget):
    """Panneau de chat complet avec Ga-ia."""
    
    send_requested = pyqtSignal(str)  # Quand l'utilisateur envoie un message

    def __init__(self, parent=None):
        super().__init__(parent)
        self._agent = GaiaAgent()
        self._messages = []
        self._init_ui()

        # Message de bienvenue
        self._add_message(ChatMessage("agent",
            "Bonjour ! Je suis **Ga-ia**, ton agent Gaia-OS.\n\n"
            f"J'accède à **{self._agent._count_tools()} outils** dans {self._agent._count_categories()} catégories.\n\n"
            "**Que veux-tu faire ?**\n"
            "• `tools` → Voir les outils disponibles\n"
            "• `cluster` → Statut du cluster\n"
            "• `aide` → Toutes les commandes\n"
            "• Ou pose-moi une question en langage naturel !"))

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # En-tête
        header = QFrame()
        header.setFixedHeight(40)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 8, 16, 8)
        header_title = QLabel("💬 Chat avec Ga-ia")
        header_title.setObjectName("title")
        header_layout.addWidget(header_title)

        self._model_selector = QComboBox()
        self._model_selector.addItems(["nemotron-nano:9b", "qwen2.5:3b", "gemma4:12b"])
        self._model_selector.setStyleSheet("font-size:10px; padding:2px 6px; max-width:150px;")
        header_layout.addWidget(self._model_selector)
        header_layout.addStretch()
        layout.addWidget(header)

        # Zone de messages (scrollable)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border:none; background:transparent; }")

        self._message_container = QWidget()
        self._message_layout = QVBoxLayout(self._message_container)
        self._message_layout.setContentsMargins(8, 8, 8, 8)
        self._message_layout.setSpacing(4)
        self._message_layout.addStretch()

        scroll.setWidget(self._message_container)
        layout.addWidget(scroll, 1)

        # Barre de saisie
        input_bar = QFrame()
        input_bar.setFixedHeight(50)
        input_bar.setStyleSheet("background:rgba(41,37,36,0.8); border-top:1px solid #292524;")
        input_layout = QHBoxLayout(input_bar)
        input_layout.setContentsMargins(12, 6, 12, 6)

        self._input = QLineEdit()
        self._input.setPlaceholderText("✏ Tape ta demande ici... (Entrée → envoi)")
        self._input.setStyleSheet("font-size:12px; padding:8px 12px; border-radius:8px;")
        self._input.returnPressed.connect(self._send_message)
        input_layout.addWidget(self._input, 1)

        self._send_btn = QPushButton("⏎ Envoyer")
        self._send_btn.setObjectName("primary")
        self._send_btn.clicked.connect(self._send_message)
        input_layout.addWidget(self._send_btn)

        layout.addWidget(input_bar)

    def _add_message(self, msg: ChatMessage):
        """Ajoute un message à l'affichage."""
        self._messages.append(msg)
        bubble = MessageBubble(msg)
        # Insérer avant le stretch
        self._message_layout.insertWidget(
            self._message_layout.count() - 1, bubble
        )
        # Auto-scroll
        QTimer.singleShot(50, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        scroll_area = self.findChild(QScrollArea)
        if scroll_area:
            scroll_area.verticalScrollBar().setValue(
                scroll_area.verticalScrollBar().maximum()
            )

    def _send_message(self):
        """Envoie le message de l'utilisateur à Ga-ia."""
        text = self._input.text().strip()
        if not text:
            return

        self._input.clear()
        self._add_message(ChatMessage("user", text))
        self.send_requested.emit(text)

        # Traitement dans un thread pour ne pas bloquer l'UI
        QTimer.singleShot(100, lambda: self._process(text))

    def _process(self, text: str):
        """Traite le message via l'agent Ga-ia."""
        try:
            response = self._agent.process(text)
            self._add_message(ChatMessage("agent", response))
        except Exception as e:
            self._add_message(ChatMessage("error", f"Erreur : {e}"))
