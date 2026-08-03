"""Gaia-Opal application registry."""
from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module
from typing import Callable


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
    AppSpec("cube", "Cube", "Dashboard central", "🧊", "ui_cube", "CubeHome", []),
    AppSpec("chat", "Chat", "Conversation avec Ga-ia", "💬", "gaia_chat", "GaiaChatPanel"),
    AppSpec("autopilot", "Autopilot", "File d'objectifs autonome", "🚀", "apps.autopilot.panel", "AutopilotPanel"),
    AppSpec("skills", "Skills", "Hub Agent Skills", "🧩", "apps.skills_hub.panel", "SkillsPanel"),
    AppSpec("codegraph", "Code Graph", "Impact radius code", "🕸", "apps.codegraph.panel", "CodeGraphPanel"),
    AppSpec("deploy", "Deploy", "Openship SIM", "📦", "apps.deploy.panel", "DeployPanel"),
    AppSpec("sense", "Sense", "RuView présence SIM", "📡", "apps.sense.panel", "SensePanel"),
    AppSpec("world", "World", "Briefs WorldMonitor SIM", "🌍", "apps.world.panel", "WorldPanel"),
    AppSpec("fleet", "Fleet", "Orca multi-goals", "🐋", "apps.fleet.panel", "FleetPanel"),
    AppSpec("files", "Fichiers", "RAG documents et snapshots", "📁", "apps.files.panel", "FilesPanel"),
    AppSpec("terminal", "Terminal", "Appel direct du ToolRegistry", "⚙", "apps.terminal.panel", "TerminalPanel"),
    AppSpec("agenda", "Agenda", "Planification quotidienne et overview", "📋", "apps.agenda.panel", "AgendaPanel"),
    AppSpec("network", "Réseau", "Wi-Fi et Bluetooth", "🌐", "apps.network.panel", "NetworkPanel"),
    AppSpec("mail", "Courriel", "Brouillons et envoi confirmé", "✉", "apps.mail.panel", "MailPanel"),
    AppSpec("studio3d", "3D", "Génération STL", "🧊", "apps.studio3d.panel", "Studio3DPanel"),
    AppSpec("dreams", "Rêves", "Rêves de Gaia et illustration", "💭", "apps.dreams.panel", "DreamsPanel"),
    AppSpec("health", "Santé", "Diagnostic système", "💚", "apps.health.panel", "HealthPanel"),
    AppSpec("github", "GitHub", "Recherche et métadonnées repo", "🐙", "apps.github.panel", "GithubPanel"),
    AppSpec("vision", "Vision", "Caméras et seuil facial", "👁", "apps.vision.panel", "VisionPanel"),
    AppSpec("voice", "Voix", "Audio local et synthèse vocale", "🔊", "apps.voice.panel", "VoicePanel"),
    AppSpec("home", "Maison", "Domotique locale", "🏠", "apps.home.panel", "HomePanel"),
]


def list_apps() -> list[AppSpec]:
    return list(_APPS)


def get_app(app_id: str) -> AppSpec | None:
    return next((app for app in _APPS if app.app_id == app_id), None)


def nav_items() -> list[tuple[str, str, str]]:
    return [(app.icon, app.title, app.description) for app in _APPS]


def build_panel(app_id: str):
    app = get_app(app_id)
    if app is None:
        raise KeyError(f"app inconnue: {app_id}")
    return _lazy(app.factory_path, app.class_name)()

