"""Gaia-Opal application registry — v11.

Organisation logique en 9 groupes de navigation expert.
Chaque app_id est unique, chaque factory_path pointe vers un panel existant.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module
from typing import Callable

from core.ui_mode import MODE_EXPERT, MODE_NOVICE, get_ui_mode


@dataclass(frozen=True)
class AppSpec:
    app_id: str
    title: str
    description: str
    icon: str
    factory_path: str
    class_name: str
    tools: list[str] = field(default_factory=list)


def _lazy(path: str, cls: str) -> Callable:
    def _factory():
        mod = import_module(path)
        klass = getattr(mod, cls)
        return klass()

    return _factory


# ══════════════════════════════════════════════════════════════════════════════
# REGISTRE DES APPLICATIONS (ordre d'affichage dans la sidebar)
# ══════════════════════════════════════════════════════════════════════════════
_APPS: list[AppSpec] = [
    # ── ✨ Ga-ia (Core) ──────────────────────────────────────────────────
    AppSpec("cube", "Cube", "Accueil Ga-ia — interface minimaliste", "🧊", "ui.ui_cube", "CubeHome", []),
    AppSpec("gaia_hub", "Ga-ia", "Chat, modèle et mode auto", "✨", "apps.gaia_hub.panel", "GaiaHubPanel"),

    # ── 💬 Communication & Création ─────────────────────────────────────
    AppSpec("chat", "Chat", "Conversation avec Ga-ia", "💬", "core.gaia_chat", "GaiaChatPanel"),
    AppSpec("voice", "Voix", "Audio local et synthèse vocale", "🔊", "apps.voice.panel", "VoicePanel"),
    AppSpec("creation_hub", "Création", "Studio V94 — image, 3D, voix, Unreal", "🎨", "apps.creation_hub.panel", "CreationHubPanel"),
    AppSpec("dreams", "Rêves", "Rêves de Gaia et illustration", "💭", "apps.dreams.panel", "DreamsPanel"),
    AppSpec("imagegen", "Images", "Génération d'images qualité", "🖼", "apps.imagegen.panel", "ImageGenPanel"),
    AppSpec("studio3d", "3D", "Génération STL", "🧊", "apps.studio3d.panel", "Studio3DPanel"),

    # ── 📅 Quotidien ────────────────────────────────────────────────────
    AppSpec("agenda", "Calendrier", "Calendrier mensuel et événements", "📅", "apps.agenda.panel", "AgendaPanel"),
    AppSpec("mail", "Courriel", "Brouillons et envoi confirmé", "✉", "apps.mail.panel", "MailPanel"),
    AppSpec("notes", "Bloc-notes", "Notes locales", "📝", "apps.notes.panel", "NotesPanel"),
    AppSpec("contacts", "Contacts", "Carnet d'adresses", "👤", "apps.contacts.panel", "ContactsPanel"),
    AppSpec("files", "Fichiers", "RAG documents et snapshots", "📁", "apps.files.panel", "FilesPanel"),

    # ── 🌐 Connectivité ─────────────────────────────────────────────────
    AppSpec("network", "Réseau", "Wi-Fi et Bluetooth", "🌐", "apps.network.panel", "NetworkPanel"),
    AppSpec("connection_hub", "Connexion", "Wi-Fi, Bluetooth, USB", "📶", "apps.connection_hub.panel", "ConnectionHubPanel"),

    # ── 🔐 Sécurité ─────────────────────────────────────────────────────
    AppSpec("pentest_hub", "Pentest Hub", "Outils d'audit et de test d'intrusion automatisés", "🔐", "apps.pentest_hub.panel", "PentestHubPanel"),
    AppSpec("plugins", "Plugins", "Écosystème open-source", "🧰", "apps.plugins.panel", "PluginsPanel"),
    AppSpec("skills", "Skills", "Hub Agent Skills", "🧩", "apps.skills_hub.panel", "SkillsPanel"),
    AppSpec("codegraph", "Code Graph", "Impact radius code", "🕸", "apps.codegraph.panel", "CodeGraphPanel"),

    # ── 🚀 Ops & Autonomie ──────────────────────────────────────────────
    AppSpec("autopilot", "Autopilot", "File d'objectifs autonome", "🚀", "apps.autopilot.panel", "AutopilotPanel"),
    AppSpec("fleet", "Fleet", "Orca multi-goals", "🐋", "apps.fleet.panel", "FleetPanel"),
    AppSpec("deploy", "Deploy", "Openship SIM", "📦", "apps.deploy.panel", "DeployPanel"),
    AppSpec("terminal", "Terminal", "Appel direct du ToolRegistry", "⚙", "apps.terminal.panel", "TerminalPanel"),
    AppSpec("github", "GitHub", "Recherche et métadonnées repo", "🐙", "apps.github.panel", "GithubPanel"),
    AppSpec("unreal", "Unreal", "Pilotage Unreal Engine × Hermes", "🎮", "apps.unreal.panel", "UnrealPanel"),

    # ── 🏠 Environnement ────────────────────────────────────────────────
    AppSpec("home", "Maison", "Domotique locale", "🏠", "apps.home.panel", "HomePanel"),
    AppSpec("vision", "Vision", "Caméras et seuil facial", "👁", "apps.vision.panel", "VisionPanel"),
    AppSpec("sense", "Sense", "RuView présence SIM", "📡", "apps.sense.panel", "SensePanel"),
    AppSpec("world", "World", "Briefs WorldMonitor SIM", "🌍", "apps.world.panel", "WorldPanel"),
    AppSpec("health", "Santé", "Diagnostic système", "💚", "apps.health.panel", "HealthPanel"),

    # ── 📁 Savoir & Documents ───────────────────────────────────────────
    AppSpec("knowledge", "Savoir", "Centre d'intelligence — mémoire et documents", "🧠", "apps.knowledge.panel", "KnowledgePanel", ["docs_query", "index_docs"]),
    AppSpec("rag", "Documents RAG", "Indexez et interrogez vos documents", "📚", "apps.rag.panel", "RagPanel"),

    # ── ⚙️ Système ──────────────────────────────────────────────────────
    AppSpec("settings", "Paramètres", "Sync comptes et métadonnées", "⚙", "apps.settings.panel", "SettingsPanel"),
    AppSpec("system", "Système", "Observabilité 2 nœuds", "🖥", "apps.system_panel.panel", "SystemPanel"),
]

# ══════════════════════════════════════════════════════════════════════════════
# NAVIGATION EXPERT — Groupes logiques (sans doublons)
# ══════════════════════════════════════════════════════════════════════════════
EXPERT_NAV_GROUPS: list[tuple[str, list[str]]] = [
    ("✨ Ga-ia", ["cube", "gaia_hub"]),
    ("💬 Parler & Créer", ["chat", "voice", "creation_hub", "dreams", "imagegen", "studio3d", "unreal"]),
    ("📅 Quotidien", ["agenda", "mail", "notes", "contacts", "files"]),
    ("🌐 Connectivité", ["network", "connection_hub"]),
    ("🔐 Sécurité", ["pentest_hub", "plugins", "skills", "codegraph"]),
    ("🚀 Ops & Autonomie", ["autopilot", "fleet", "deploy", "terminal", "github", "unreal"]),
    ("🏠 Environnement", ["home", "vision", "sense", "world", "health"]),
    ("📁 Savoir & Documents", ["knowledge", "rag"]),
    ("⚙️ Système", ["settings", "system"]),
]

# Index rapide
_APP_BY_ID = {a.app_id: a for a in _APPS}
APP_COUNT = len(_APPS)  # 34 apps

# --- Layout dynamique (Volume 33) ---
_panel_order: list[str] = []
_dynamic_apps: dict[str, AppSpec] = {}


def set_panel_order(ids: list[str]) -> None:
    """Applique l'ordre des panneaux (layout persisté V33)."""
    global _panel_order
    valid: list[str] = []
    seen: set[str] = set()
    for aid in ids:
        aid = str(aid).strip()
        if not aid or aid in seen:
            continue
        if aid in _APP_BY_ID or aid in _dynamic_apps:
            valid.append(aid)
            seen.add(aid)
    _panel_order = valid


def ensure_registry_apps_in_layout() -> bool:
    """Ajoute les apps du registre absentes du layout persisté (migration)."""
    default = [a.app_id for a in _APPS]
    current = panel_order()
    if not current:
        return False
    missing = [aid for aid in default if aid not in current]
    if not missing:
        return False
    new_order = list(current)
    for aid in missing:
        default_idx = default.index(aid)
        insert_at = len(new_order)
        for j in range(default_idx - 1, -1, -1):
            pred = default[j]
            if pred in new_order:
                insert_at = new_order.index(pred) + 1
                break
        else:
            for succ in default[default_idx + 1 :]:
                if succ in new_order:
                    insert_at = new_order.index(succ)
                    break
        new_order.insert(insert_at, aid)
    set_panel_order(new_order)
    return True


def panel_order() -> list[str]:
    """Ordre courant des panneaux (défaut : ordre d'enregistrement _APPS)."""
    return list(_panel_order) if _panel_order else [a.app_id for a in _APPS]


def register_app(spec: AppSpec) -> None:
    """Enregistre une app dynamique (V33)."""
    if spec is None or not getattr(spec, "app_id", ""):
        raise ValueError("spec invalide : app_id requis")
    _dynamic_apps[spec.app_id] = spec


def unregister_app(app_id: str) -> None:
    """Retire une app dynamique (V33)."""
    _dynamic_apps.pop(app_id, None)


def dynamic_apps() -> list[AppSpec]:
    """Apps dynamiques enregistrées."""
    return list(_dynamic_apps.values())


def list_apps() -> list[AppSpec]:
    """Apps du layout courant."""
    if _panel_order:
        return [s for s in (get_app(i) for i in _panel_order) if s is not None]
    return list(_APPS)


def list_nav_apps(mode: str | None = None) -> list[AppSpec]:
    """Apps visibles dans la sidebar selon le mode."""
    mode = (mode or get_ui_mode()).strip().lower()
    if mode == MODE_NOVICE:
        cube = _APP_BY_ID.get("cube")
        return [cube] if cube else []
    return [a for a in _APPS if a.app_id != "cube"]


def expert_nav_groups() -> list[tuple[str, list[AppSpec]]]:
    """Groupes de navigation expert — filtrés sur le layout courant."""
    order = panel_order()
    in_order = set(order)
    out: list[tuple[str, list[AppSpec]]] = []
    for title, ids in EXPERT_NAV_GROUPS:
        specs = [_APP_BY_ID[i] for i in ids if i in _APP_BY_ID and i in in_order]
        if specs:
            out.append((title, specs))
    grouped: set[str] = {i for _, ids in EXPERT_NAV_GROUPS for i in ids}
    extras: list[AppSpec] = []
    for aid in order:
        if aid == "cube" or aid in grouped:
            continue
        spec = get_app(aid)
        if spec is not None:
            extras.append(spec)
    if extras:
        out.append(("Modules", extras))
    return out


def get_app(app_id: str) -> AppSpec | None:
    return _APP_BY_ID.get(app_id) or _dynamic_apps.get(app_id)


def nav_items(mode: str | None = None) -> list[tuple[str, str, str]]:
    return [(app.icon, app.title, app.description) for app in list_nav_apps(mode)]


def panel_index(app_id: str) -> int:
    """Index du panneau dans le layout courant, -1 si absent."""
    if _panel_order:
        try:
            return _panel_order.index(app_id)
        except ValueError:
            return -1
    for i, app in enumerate(_APPS):
        if app.app_id == app_id:
            return i
    return -1


def build_panel(app_id: str):
    app = get_app(app_id)
    if app is None:
        raise KeyError(f"app inconnue: {app_id}")
    return _lazy(app.factory_path, app.class_name)()
