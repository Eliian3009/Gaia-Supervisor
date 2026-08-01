"""GaiaChat — Panneau de conversation avec Ga-ia (agent ToolRegistry).
Widget PyQt6 intégrable dans Gaia-Opal.
Permet de dialoguer en langage naturel avec les 142 outils du cluster.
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
    """Agent conversationnel Ga-ia — LLM naturel (Ollama local) + ToolRegistry.

    - Réponses naturelles via nemotron-nano:9b (local, offline, gratuit)
    - Function-calling : détecte appels outils -> exécute -> réponse finale
    - Fallback heuristique si Ollama indisponible
    - Commandes explicites : `tools`, `tool <nom>`, `!<outil>`, `aide`
    """
    def __init__(self):
        self._registry = None
        self._load_tools()
        self._model = "nemotron-nano:9b"
        self._history = []   # [{role, content}]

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

    def _tool_schema(self) -> list[dict]:
        """Retourne le schema des outils pour function-calling (format OpenAI)."""
        if self.registry is None:
            return []
        schemas = []
        for t in self.registry.find():
            name = t.name if hasattr(t, 'name') else t.get('name', '?')
            desc = t.description if hasattr(t, 'description') else t.get('description', '')
            cat = t.category if hasattr(t, 'category') else t.get('category', '')
            params = {"type": "object", "properties": {}, "additionalProperties": True}
            schemas.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": f"[{cat}] {desc[:100]}",
                    "parameters": params
                }
            })
        return schemas

    def set_model(self, model: str):
        self._model = model

    def _tool_context(self) -> str:
        """Construit le contexte des outils pour le LLM."""
        if self.registry is None:
            return ""
        cats = self.registry.list_by_category()
        lines = [f"{len(cats)} catégories, {self._count_tools()} outils au total."]
        for cat, tools_list in sorted(cats.items()):
            names = ", ".join(t.get("name", "?") for t in tools_list[:8])
            lines.append(f"- [{cat}] : {names}")
        return "\n".join(lines)

    def process(self, user_input: str) -> str:
        """Traite l'entrée utilisateur et retourne une réponse naturelle."""
        if not user_input.strip():
            return "Dis-moi ce que tu veux faire !"

        text = user_input.strip()

        # === Commandes explicites (non-LLM) ===
        low = text.lower()
        if low in ("help", "aide", "?"):
            return self._cmd_help()
        if low == "tools" or low.startswith("tool ") or low == "outils":
            return self._cmd_list_tools(text)
        if low.startswith("!") or "exécute " in low or "lance " in low:
            return self._cmd_call_tool(text)
        if low in ("status", "état", "cluster"):
            return self._cmd_status()
        if low in ("thèmes", "themes", "theme"):
            return self._cmd_themes()

        # === Actions naturelles (hors-LLM, deterministes + offline) ===
        action = self._action_from_intent(text)
        if action:
            return action

        # === LLM avec function-calling ===
        reply = self._llm_reply_with_tools(text)
        if reply:
            self._push_history(text, reply)
            return reply

        # === Fallback heuristique ===
        return self._heuristic(text)

    def _llm_reply_with_tools(self, text: str) -> str:
        """Appelle Ollama avec function-calling: detecte appels outils -> execute -> reponse finale."""
        try:
            from core.gaia_common import ollama_chat, cfg
        except Exception:
            return ""

        # 1. Premier appel: LLM decide s'il faut utiliser des outils
        sys_p = (
            "Tu es Ga-ia, l'assistant personnel du système Gaia-OS. "
            "Tu es serviable, concis et en français. "
            "Le cluster Gaia comporte 3 nœuds : VM (10.0.0.10), PC Puissance (10.0.0.1, Ollama), "
            "Mini-PC (10.0.0.2). Tu as accès à un ToolRegistry d'outils. "
            "Contexte des outils disponibles :\n" + self._tool_context() + "\n\n"
            "Si la demande nécessite une action via un outil, réponds UNIQUEMENT avec un JSON :\n"
            '{"tool_calls": [{"name": "nom_outil", "arguments": {"arg": "val"}}]}\n'
            "Si aucun outil n'est nécessaire, réponds normalement en français."
        )
        messages = [{"role": "system", "content": sys_p}]
        for h in self._history[-5:]:
            messages.append(h)
        messages.append({"role": "user", "content": text})

        try:
            out = ollama_chat(messages, model=self._model, timeout=60, format="json")
            if not out:
                return ""
        except Exception:
            return ""

        # 2. Essaye de parser JSON tool_calls
        tool_calls = None
        try:
            match = re.search(r'\{.*"tool_calls".*\}', out, re.DOTALL)
            if match:
                data = json.loads(match.group())
                tool_calls = data.get("tool_calls")
        except Exception:
            pass

        if not tool_calls:
            # Pas d'appel outil -> reponse naturelle directe
            return out.strip()

        # 3. Execute les outils
        tool_results = []
        for call in tool_calls:
            name = call.get("name")
            args = call.get("arguments", {})
            if not name:
                continue
            try:
                result = self.registry.call(name, **args)
                tool_results.append({"tool": name, "result": result})
            except Exception as e:
                tool_results.append({"tool": name, "result": {"ok": False, "error": str(e)}})

        # 4. Second appel: LLM formule la reponse finale avec les resultats
        sys_p2 = (
            "Tu es Ga-ia. Tu as execute des outils. Voici les resultats :\n"
            + json.dumps(tool_results, ensure_ascii=False, indent=2)
            + "\n\nRéponds de façon naturelle et concise en français en integrant ces resultats."
        )
        messages2 = [{"role": "system", "content": sys_p2}]
        messages2.append({"role": "user", "content": text})
        try:
            final = ollama_chat(messages2, model=self._model, timeout=60)
            return final.strip() if final else "Outils exécutés (voir détails ci-dessus)."
        except Exception:
            # Fallback: formatte les resultats manuellement
            lines = ["**Outils exécutés :**"]
            for tr in tool_results:
                r = tr["result"]
                if r.get("ok"):
                    data = {k: v for k, v in r.items() if k != "ok"}
                    lines.append(f"✅ `{tr['tool']}` → {json.dumps(data, ensure_ascii=False)[:200]}")
                else:
                    lines.append(f"⚠ `{tr['tool']}` → {r.get('error', 'erreur')}")
            return "\n".join(lines)

    def _push_history(self, user_text, agent_text):
        self._history.append({"role": "user", "content": user_text})
        self._history.append({"role": "assistant", "content": agent_text})
        if len(self._history) > 20:
            self._history = self._history[-20:]

    def _action_from_intent(self, text: str):
        """Mappe une demande en langage naturel vers une action reelle (offline).

        Retourne la reponse texte si une intention d'action est detectee,
        sinon None (on laisse le LLM / heuristic reprendre).
        """
        low = text.lower()

        # --- WiFi / recherche reseau ---
        if any(k in low for k in ("recherche wifi", "scan wifi", "wifi", "reseaux wifi",
                                   "reseau sans fil", "recherche reseau")):
            try:
                from modules.network_devices import wifi_networks
                nets = wifi_networks()
                if not nets:
                    return "📡 Aucun réseau WiFi détecté (ou interface indisponible)."
                lines = [f"📡 **{len(nets)} réseaux WiFi :**\n"]
                for n in nets[:15]:
                    ssid = n.get("ssid") or "(caché)"
                    sig = n.get("signal", n.get("quality", "?"))
                    sec = n.get("security", "")
                    lines.append(f"• `{ssid}` — {sig}%" + (f" · {sec}" if sec else ""))
                return "\n".join(lines)
            except Exception as e:
                return f"⚠ WiFi : {e}"

        # --- Scan reseau complet ---
        if any(k in low for k in ("scan reseau", "scanner le reseau", "scan le reseau",
                                   "scan complet", "scan le réseau")):
            try:
                from modules.network_devices import scan
                d = scan()
                if d.get("ok"):
                    hosts = d.get("hosts", [])
                    lines = [f"🌐 **Scan réseau : {len(hosts)} hôtes**\n"]
                    for h in hosts[:15]:
                        lines.append(f"• {h.get('ip')} — {h.get('name', h.get('mac', '?'))}")
                    return "\n".join(lines)
                return f"⚠ Scan : {d.get('error')}"
            except Exception as e:
                return f"⚠ Scan réseau : {e}"

        # --- Creation 3D ---
        if any(k in low for k in ("genere", "genère", "cree", "crée", "fais une piece",
                                   "fais un modele", "creation 3d", "modele 3d", "piece 3d",
                                   "un support", "un boitier", "une piece")):
            prompt = text
            for pre in ("genere", "genère", "cree", "crée", "fais"):
                if pre in low:
                    idx = low.find(pre)
                    prompt = text[idx + len(pre):].strip(" :,-")
                    break
            if len(prompt) < 5:
                return ("🧊 Donne une description de la pièce à créer, "
                        "ex: « génère un support de téléphone inclinable 60mm »")
            try:
                from modules.gaia_3d import generate
                d = generate(prompt)
                if d.get("ok"):
                    return (f"✅ **{d['name']}** généré.\n"
                            f"📄 `{d['stl']}`\n"
                            f"💾 {d.get('size_kb')} KB | vol={d.get('volume')} | verts={d.get('verts')}\n"
                            f"👉 Ouvre l'onglet **Générateur 3D** pour le visualiser.")
                return f"⚠ 3D : {d.get('error')}"
            except Exception as e:
                return f"⚠ 3D : {e}"

        # --- Snapshot camera ---
        if any(k in low for k in ("snapshot", "photo", "capture", "prends une photo")):
            try:
                import requests
                from core.gaia_common import cfg
                host = cfg("server_host", "127.0.0.1")
                port = cfg("server_port", 8001)
                r = requests.get(f"http://{host}:{port}/api/snapshot", timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    return f"📸 Snapshot capturé : `{d.get('path', '?')}`"
                return f"⚠ Snapshot : {r.status_code}"
            except Exception as e:
                return f"⚠ Caméra (snapshot) : {e} — le serveur doit tourner."

        # --- RAG : recherche dans les docs indexees ---
        if any(k in low for k in ("rag", "recherche dans", "cherche dans", "base de connaissances",
                                   "mes docs", "mes documents", "index")):
            # extrait la question (apres les mots declencheurs)
            q = text
            for pre in ("cherche dans", "recherche dans", "rag"):
                if pre in low:
                    idx = low.find(pre)
                    q = text[idx + len(pre):].strip(" :,-")
                    break
            if len(q) < 3:
                q = text
            try:
                from modules.rag_docs import query as rag_query, index_info
                info = index_info()
                if not info.get("indexed", 0):
                    return ("📚 RAG : aucun document indexé. Lance l'indexation "
                            "(`index_docs()`) ou ajoute des fichiers dans D:\\Gaia\\docs.")
                res = rag_query(q, top_k=3)
                if not res:
                    return f"📚 Aucun résultat pour « {q} »."
                lines = [f"📚 **RAG — {len(res)} résultats pour « {q} » :**\n"]
                for i, r in enumerate(res, 1):
                    src = r.get("source", "?")
                    txt = r.get("text", "")[:200].replace("\n", " ")
                    lines.append(f"{i}. `[{src}]` {txt}…")
                return "\n".join(lines)
            except Exception as e:
                return f"⚠ RAG : {e}"

        # --- Volume d'apprentissage (roadmap 1-5) ---
        import re as _re
        m_vol = _re.search(r"volume\s*([1-5])", low)
        if m_vol:
            try:
                from modules.learning_resources import get_volume
                r = get_volume(m_vol.group(1))
                if not r.get("ok"):
                    return f"⚠ Volume : {r.get('error')}"
                lines = [f"📚 **Volume {r['volume']} — {r['titre']}** ({r['duree']})\n",
                         f"🎯 But : {r['but']}",
                         f"✅ À la fin de ce volume tu dois pouvoir : {r['exercice']}\n",
                         f"**Cours ({len(r['courses'])}) — source: Developer-Y/cs-video-courses :**"]
                for i, c in enumerate(r["courses"], 1):
                    lines.append(f"{i}. **{c['title']}** ({c['domain']})\n   {c['url']}")
                return "\n".join(lines)
            except Exception as e:
                return f"⚠ Volume : {e}"

        # --- Cours CS video (catalogue Developer-Y) ---
        if any(k in low for k in ("cours", "course", "formation", "apprendre", "tutoriel", "video lecture")):
            try:
                from modules.learning_resources import find_course
                topic = text
                for pre in ("donne", "cours sur", "cours de", "course on", "formation sur",
                            "apprendre", "tutoriel", "video"):
                    if pre in low:
                        idx = low.find(pre)
                        topic = text[idx + len(pre):].strip(" :,-")
                        break
                if len(topic) < 2:
                    topic = text
                r = find_course(topic, 6)
                if not r.get("ok") or not r.get("courses"):
                    return f"📚 Aucun cours trouvé pour « {topic} »."
                lines = [f"📚 **Cours vidéo gratuits sur « {topic} »** (source: Developer-Y/cs-video-courses) :\n"]
                for i, c in enumerate(r["courses"], 1):
                    lines.append(f"{i}. **{c['title']}** ({c['domain']})\n   {c['url']}")
                return "\n".join(lines)
            except Exception as e:
                return f"⚠ Cours : {e}"

        return None

    def _heuristic(self, text: str) -> str:
        """Fallback sans LLM (Ollama down)."""
        low = text.lower()
        for keyword, intent in [
            ("cluster", "status"), ("santé", "health"), ("réseau", "network"),
            ("scan", "network"), ("outil", "tools"), ("contenu", "tools"),
            ("disponible", "tools"), ("aide", "help"), ("création 3d", "3d"),
            ("imprimante", "3d"), ("email", "email"), ("courriel", "email"),
            ("agenda", "agenda"), ("rappel", "agenda"), ("rendez-vous", "agenda"),
        ]:
            if keyword in low:
                fn = getattr(self, f"_intent_{intent}", None)
                if fn:
                    return fn()
        return (
            "🧊 Je n'arrive pas à contacter le LLM local (Ollama). "
            "Vérifie qu'Ollama tourne sur 127.0.0.1:11434.\n\n"
            "En attendant, voici mes commandes : `tools`, `cluster`, `aide`…"
        )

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

        try:
            result = self.registry.call(tool_name, **kwargs)
        except Exception as e:
            return f"⚠ Erreur appel outil : {e}"

        if result.get("ok"):
            data = {k: v for k, v in result.items() if k != "ok"}
            if data:
                return f"**✅ {tool_name} OK :**\n```json\n{json.dumps(data, indent=2, ensure_ascii=False)[:500]}\n```"
            return f"**✅ {tool_name} exécuté avec succès**"
        else:
            error = result.get("error", "erreur inconnue")
            similar = self.registry.find(tool_name)
            tip = ""
            if similar:
                names = [s.get("name", "?") if isinstance(s, dict) else (s.name if hasattr(s, 'name') else "?") for s in similar[:3]]
                tip = f"\n💡 Outils similaires : `{'`, `'.join(names)}`"
            return f"⚠ **{error}**{tip}"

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
            "• **Ga-ia Violet** — Violet profond, mauve\n"
            "• **Gaia Retro 70** — Orange fané, brun rouille, 70/80 (défaut)\n\n"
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