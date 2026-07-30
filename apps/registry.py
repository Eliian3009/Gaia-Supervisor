"""apps/registry.py — Registre central des applications Gaia-OS / Opal.

Ga-ia-OS = hub : chaque app expose des outils combinés via un panneau.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, List, Optional


@dataclass
class AppSpec:
    id: str
    icon: str
    title: str
    description: str
    factory: Callable
    tools_used: List[str] = field(default_factory=list)


def _lazy(path: str, cls_name: str):
    """Import différé pour ne pas casser le boot si une dep manque."""
    def factory():
        import importlib
        mod = importlib.import_module(path)
        return getattr(mod, cls_name)()
    return factory


_APPS: List[AppSpec] = [
    AppSpec(
        "cube", "🧊", "Cube", "Dashboard central Gaia",
        _lazy("ui_cube", "CubeHome"),
        ["nodes_list", "nodes_healthcheck", "diagnose", "status"],
    ),
    AppSpec(
        "chat", "💬", "Chat", "Conversation avec Ga-ia + ToolRegistry",
        _lazy("gaia_chat", "GaiaChatPanel"),
        ["generate_response", "ask_agent", "router_dispatch"],
    ),
    AppSpec(
        "files", "📁", "Fichiers", "Mémoire RAG + archives",
        _lazy("apps.files.panel", "FilesPanel"),
        ["query", "index_docs", "list_snapshots", "vault_query"],
    ),
    AppSpec(
        "terminal", "⚙", "Terminal", "Appel direct ToolRegistry",
        _lazy("apps.terminal.panel", "TerminalPanel"),
        [],
    ),
    AppSpec(
        "agenda", "📋", "Agenda", "Planification quotidienne",
        _lazy("apps.agenda.panel", "AgendaPanel"),
        ["agenda_list", "agenda_add", "agenda_del", "agenda_toggle", "overview"],
    ),
    AppSpec(
        "network", "🌐", "Réseau", "Wi‑Fi + Bluetooth (scan / connect / pair)",
        _lazy("apps.network.panel", "NetworkPanel"),
        ["wifi_scan", "wifi_connect", "wifi_disconnect", "wifi_status",
         "bt_scan", "bt_pair", "bt_connect", "bt_sync", "bt_disconnect"],
    ),
    AppSpec(
        "mail", "✉", "Courriel", "Mail local Trust=0 (brouillon + confirm)",
        _lazy("apps.mail.panel", "MailPanel"),
        ["test_connection", "draft", "confirm_send"],
    ),
    AppSpec(
        "studio3d", "🧊", "3D", "Conception STL / CadQuery",
        _lazy("apps.studio3d.panel", "Studio3DPanel"),
        ["generate"],
    ),
    AppSpec(
        "dreams", "💭", "Rêves", "Génération onirique locale",
        _lazy("apps.dreams.panel", "DreamsPanel"),
        ["dream_cycle", "dream_last", "dream_all", "illustrate"],
    ),
    AppSpec(
        "health", "💚", "Santé", "Diagnostic système + présence",
        _lazy("apps.health.panel", "HealthPanel"),
        ["diagnose", "get_status"],
    ),
    AppSpec(
        "github", "🐙", "GitHub", "Recherche / analyse repos (Trust=0)",
        _lazy("apps.github.panel", "GithubPanel"),
        ["search_repos", "repo_info", "analyze_local"],
    ),
    AppSpec(
        "vision", "👁", "Vision", "Caméras + présence + seuils faces",
        _lazy("apps.vision.panel", "VisionPanel"),
        ["list_cameras", "get_status", "recommended_threshold"],
    ),
    AppSpec(
        "voice", "🎙", "Voix", "Micros / TTS local",
        _lazy("apps.voice.panel", "VoicePanel"),
        ["list_audio_devices", "speak", "speak_greeting"],
    ),
    AppSpec(
        "home", "🏠", "Domotique", "Appareils locaux ON/OFF",
        _lazy("apps.home.panel", "HomePanel"),
        ["list_devices", "toggle"],
    ),
]


def list_apps() -> List[AppSpec]:
    return list(_APPS)


def get_app(app_id: str) -> Optional[AppSpec]:
    for a in _APPS:
        if a.id == app_id:
            return a
    return None


def nav_items():
    """Tuples (icon, title, description) pour la sidebar Opal."""
    return [(a.icon, a.title, a.description) for a in _APPS]


def build_panel(app_id: str):
    """Instancie le panneau ; lève si factory échoue."""
    spec = get_app(app_id)
    if spec is None:
        raise KeyError(f"app inconnue: {app_id}")
    return spec.factory()
