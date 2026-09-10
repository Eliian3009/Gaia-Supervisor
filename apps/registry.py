"""Gaia-Opal application registry."""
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


_APPS: list[AppSpec] = [
    AppSpec("cube", "Cube", "Accueil Ga-ia — interface minimaliste", "🧊", "ui.ui_cube", "CubeHome", []),
    AppSpec("gaia_hub", "Ga-ia", "Chat, modèle et mode auto", "✨", "apps.gaia_hub.panel", "GaiaHubPanel"),
    AppSpec("creation_hub", "Création", "Hub création multimédia", "🎨", "apps.creation_hub.panel", "CreationHubPanel"),
    AppSpec("connection_hub", "Connexion", "Wi-Fi, Bluetooth, USB", "📶", "apps.connection_hub.panel", "ConnectionHubPanel"),
    AppSpec("pentest_hub", "Pentest Hub", "Outils d'audit et de test d'intrusion automatisés", "🔐", "apps.pentest_hub.panel", "PentestHubPanel"),
    AppSpec("rag", "Documents RAG", "Indexez et interrogez vos documents", "📚", "apps.rag.panel", "RagPanel"),
    AppSpec("settings", "Paramètres", "Sync comptes et métadonnées", "⚙", "apps.settings.panel", "SettingsPanel"),
    AppSpec("notes", "Bloc-notes", "Notes locales", "📝", "apps.notes.panel", "NotesPanel"),
    AppSpec("contacts", "Contacts", "Carnet d'adresses", "👤", "apps.contacts.panel", "ContactsPanel"),
    AppSpec("chat", "Chat", "Conversation avec Ga-ia", "💬", "gaia_chat", "GaiaChatPanel"),
    AppSpec("autopilot", "Autopilot", "File d'objectifs autonome", "🚀", "apps.autopilot.panel", "AutopilotPanel"),
    AppSpec("skills", "Skills", "Hub Agent Skills", "🧩", "apps.skills_hub.panel", "SkillsPanel"),
    AppSpec("plugins", "Plugins", "Écosystème open-source (V140)", "🧰", "apps.plugins.panel", "PluginsPanel"),
    AppSpec("codegraph", "Code Graph", "Impact radius code", "🕸", "apps.codegraph.panel", "CodeGraphPanel"),
    AppSpec("deploy", "Deploy", "Openship SIM", "📦", "apps.deploy.panel", "DeployPanel"),
    AppSpec("sense", "Sense", "RuView présence SIM", "📡", "apps.sense.panel", "SensePanel"),
    AppSpec("world", "World", "Briefs WorldMonitor SIM", "🌍", "apps.world.panel", "WorldPanel"),
    AppSpec("fleet", "Fleet", "Orca multi-goals", "🐋", "apps.fleet.panel", "FleetPanel"),
    AppSpec("files", "Fichiers", "RAG documents et snapshots", "📁", "apps.files.panel", "FilesPanel"),
    AppSpec("knowledge", "Savoir", "Centre d'intelligence — mémoire et documents", "🧠",
            "apps.knowledge.panel", "KnowledgePanel", ["docs_query", "index_docs"]),
    AppSpec("terminal", "Terminal", "Appel direct du ToolRegistry", "⚙", "apps.terminal.panel", "TerminalPanel"),
    AppSpec("agenda", "Calendrier", "Calendrier mensuel et événements", "📅", "apps.agenda.panel", "AgendaPanel"),
    AppSpec("network", "Réseau", "Wi-Fi et Bluetooth", "🌐", "apps.network.panel", "NetworkPanel"),
    AppSpec("mail", "Courriel", "Brouillons et envoi confirmé", "✉", "apps.mail.panel", "MailPanel"),
    AppSpec("studio3d", "3D", "Génération STL", "🧊", "apps.studio3d.panel", "Studio3DPanel"),
    AppSpec("unreal", "Unreal", "Pilotage Unreal Engine × Hermes", "🎮", "apps.unreal.panel", "UnrealPanel"),
    AppSpec("dreams", "Rêves", "Rêves de Gaia et illustration", "💭", "apps.dreams.panel", "DreamsPanel"),
    AppSpec("imagegen", "Images", "Génération d'images qualité", "🖼", "apps.imagegen.panel", "ImageGenPanel"),
    AppSpec("health", "Santé", "Diagnostic système", "💚", "apps.health.panel", "HealthPanel"),
    AppSpec("system", "Système", "Observabilité 2 nœuds (V145)", "🖥", "apps.system_panel.panel", "SystemPanel"),
    AppSpec("github", "GitHub", "Recherche et métadonnées repo", "🐙", "apps.github.panel", "GithubPanel"),
    AppSpec("vision", "Vision", "Caméras et seuil facial", "👁", "apps.vision.panel", "VisionPanel"),
    AppSpec("voice", "Voix", "Audio local et synthèse vocale", "🔊", "apps.voice.panel", "VoicePanel"),
    AppSpec("home", "Maison", "Domotique locale", "🏠", "apps.home.panel", "HomePanel"),
]

# Mode expert — sidebar regroupée (Cube masqué)
EXPERT_NAV_GROUPS: list[tuple[str, list[str]]] = [
    ("✨ Ga-ia", ["cube", "gaia_hub"]),
    ("💬 Parler & Créer", ["chat", "dreams", "studio3d", "voice", "imagegen", "creation_hub"]),
    ("📅 Quotidien", ["agenda", "mail", "files", "knowledge", "rag", "network", "plugins", "notes", "contacts"]),
    ("🏠 Environnement", ["home", "sense", "world", "vision", "connection_hub"]),
    ("🚀 Agent & Ops", ["autopilot", "skills", "fleet", "deploy", "terminal", "codegraph", "health", "github", "unreal", "pentest_hub"]),
    ("📁 Fichiers & Savoir", ["files", "knowledge", "rag"]),
    ("⚙ Paramètres", ["settings"]),
]

_APP_BY_ID = {a.app_id: a for a in _APPS}

# Nombre d'apps statiques (hors panneaux dynamiques V33)
APP_COUNT = len(_APPS)

# --- Layout dynamique (Volume 33 — panneaux dynamiques) ---
# _panel_order : ordre courant des panneaux (persisté dans state/layout.json).
# Vide = ordre par défaut (_APPS). Appliqué par GaiaOpalWindow au boot puis
# maintenu à chaud par add_panel()/remove_panel().
_panel_order: list[str] = []
# Apps ajoutées à chaud (add_panel avec spec) — non présentes dans _APPS.
_dynamic_apps: dict[str, AppSpec] = {}


def set_panel_order(ids: list[str]) -> None:
    """Applique l'ordre des panneaux (layout persisté V33).

    - ids : app_ids dans l'ordre voulu ; inconnus et doublons ignorés.
    - appel successif : remplace l'ordre (pas de cumul).
    """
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
    """Ajoute les apps du registre absentes du layout persisté (migration).

    Corrige les installations dont state/layout.json date d'avant l'ajout
    de nouveaux hubs (ex. gaia_hub) — sans cela panel_index() renvoie -1.
    """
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
    """Enregistre une app dynamique (V33) — ajout de panneau à chaud.

    Ne modifie PAS la liste statique _APPS : l'app n'existe que pour la
    session courante (et est re-enregistrée au boot via le layout persisté).
    """
    if spec is None or not getattr(spec, "app_id", ""):
        raise ValueError("spec invalide : app_id requis")
    _dynamic_apps[spec.app_id] = spec


def unregister_app(app_id: str) -> None:
    """Retire une app dynamique du registre (V33) — no-op si statique."""
    _dynamic_apps.pop(app_id, None)


def dynamic_apps() -> list[AppSpec]:
    """Apps dynamiques enregistrées (V33) — pour persistance du layout."""
    return list(_dynamic_apps.values())


def list_apps() -> list[AppSpec]:
    """Apps du layout courant — ordre dynamique si appliqué (V33)."""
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
    """Groupes de navigation expert — filtrés sur le layout courant (V33).

    Les panneaux retirés du layout disparaissent des groupes ; les panneaux
    ajoutés à chaud (ou hors groupes) atterrissent dans un groupe « Modules ».
    """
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
    """Index du panneau dans le layout courant (V33), -1 si absent.

    Avec un ordre dynamique appliqué (set_panel_order), l'index suit l'ordre
    persisté ; sinon l'ordre statique _APPS fait foi.
    """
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
