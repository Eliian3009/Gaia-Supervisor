"""Contrats de validation — modules Gaia-Opal (UI + outils)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ModuleContract:
    """Attributs UI requis + outils optionnels à smoke-tester."""

    app_id: str
    title: str
    required_attrs: tuple[str, ...] = ()
    callable_attrs: tuple[str, ...] = ()
    smoke_tools: tuple[str, ...] = ()
    notes: str = ""


# cube + chat ont des panneaux hors apps/*/panel.py
MODULE_CONTRACTS: tuple[ModuleContract, ...] = (
    ModuleContract("cube", "Cube", notes="Mode simple — GaiaMinimalShell"),
    ModuleContract(
        "chat",
        "Chat",
        required_attrs=("_input", "_send_btn"),
        notes="GaiaChatPanel",
    ),
    ModuleContract(
        "gaia_hub",
        "Ga-ia",
        required_attrs=("_chat",),
        notes="Hub chat — auto via chrome shell (ShellHeader.auto_toggle)",
    ),
    ModuleContract(
        "creation_hub",
        "Création",
        required_attrs=("r18_toggle", "quality", "fidelity"),
        notes="Hub création multimédia",
    ),
    ModuleContract(
        "connection_hub",
        "Connexion",
        required_attrs=("wifi_list", "bt_list", "usb_list"),
        notes="Hub Wi-Fi / BT / USB",
    ),
    ModuleContract(
        "settings",
        "Paramètres",
        required_attrs=("table",),
        callable_attrs=("refresh",),
        smoke_tools=("account_sync_status",),
    ),
    ModuleContract(
        "notes",
        "Bloc-notes",
        required_attrs=("notes_list", "title_edit", "body_edit"),
        callable_attrs=("refresh",),
        smoke_tools=("notes_list",),
    ),
    ModuleContract(
        "contacts",
        "Contacts",
        required_attrs=("contacts_list", "name_edit"),
        callable_attrs=("refresh",),
        smoke_tools=("contacts_list",),
    ),
    ModuleContract(
        "autopilot",
        "Autopilot",
        required_attrs=("summary", "goal_edit", "friendly_result"),
        callable_attrs=("refresh", "_on", "_off"),
        smoke_tools=("autopilot_status",),
    ),
    ModuleContract(
        "skills",
        "Skills",
        required_attrs=("list", "body", "query"),
        callable_attrs=("refresh",),
        smoke_tools=("skills_list",),
    ),
    ModuleContract(
        "codegraph",
        "Code Graph",
        required_attrs=("output",),
        callable_attrs=("refresh",),
        smoke_tools=("crg_build",),
    ),
    ModuleContract(
        "deploy",
        "Deploy",
        required_attrs=("friendly_result", "output"),
        callable_attrs=("refresh",),
        smoke_tools=("openship_status", "openship_list"),
    ),
    ModuleContract(
        "sense",
        "Sense",
        required_attrs=("friendly_result", "room"),
        callable_attrs=("refresh",),
        smoke_tools=("ruview_presence",),
    ),
    ModuleContract(
        "world",
        "World",
        required_attrs=("friendly_result",),
        callable_attrs=("refresh",),
        smoke_tools=("worldmonitor_brief",),
    ),
    ModuleContract(
        "fleet",
        "Fleet",
        required_attrs=("output",),
        callable_attrs=("refresh",),
        smoke_tools=("orca_spawn",),
    ),
    ModuleContract(
        "files",
        "Fichiers",
        required_attrs=("query_edit", "friendly_result"),
        callable_attrs=("_query", "_index"),
        smoke_tools=("list_snapshots",),
    ),
    ModuleContract(
        "knowledge",
        "Savoir",
        required_attrs=("_search", "_results", "friendly_result"),
        callable_attrs=("_on_search", "_on_add", "_on_index"),
        smoke_tools=("docs_query",),
    ),
    ModuleContract(
        "terminal",
        "Terminal",
        required_attrs=("tool_name", "args", "output"),
    ),
    ModuleContract(
        "agenda",
        "Calendrier",
        required_attrs=("calendar", "events_list", "month_label"),
        callable_attrs=("refresh",),
        smoke_tools=("calendar_month_grid",),
    ),
    ModuleContract(
        "network",
        "Réseau",
        required_attrs=("wifi_list", "bt_list", "wifi_status"),
        callable_attrs=("_wifi_scan", "_wifi_status"),
        smoke_tools=("wifi_status", "bt_status"),
    ),
    ModuleContract(
        "mail",
        "Courriel",
        required_attrs=("to_edit", "body_edit", "output"),
        callable_attrs=("refresh",),
        smoke_tools=("list_messages",),
    ),
    ModuleContract(
        "studio3d",
        "3D",
        required_attrs=("prompt", "friendly_result"),
    ),
    ModuleContract(
        "unreal",
        "Unreal",
        required_attrs=("friendly_result",),
        callable_attrs=("refresh",),
    ),
    ModuleContract(
        "dreams",
        "Rêves",
        required_attrs=("friendly_result",),
        callable_attrs=("refresh",),
    ),
    ModuleContract(
        "imagegen",
        "Images",
        required_attrs=("friendly_result",),
        callable_attrs=("refresh",),
    ),
    ModuleContract(
        "health",
        "Santé",
        required_attrs=("friendly_result", "summary"),
        callable_attrs=("refresh",),
        smoke_tools=("diagnose",),
    ),
    ModuleContract(
        "github",
        "GitHub",
        required_attrs=("friendly_result", "query"),
    ),
    ModuleContract(
        "vision",
        "Vision",
        required_attrs=("camera_list", "friendly_result"),
        callable_attrs=("refresh",),
        smoke_tools=("list_cameras",),
    ),
    ModuleContract(
        "voice",
        "Voix",
        required_attrs=("device_list", "friendly_result"),
        callable_attrs=("refresh",),
    ),
    ModuleContract(
        "home",
        "Maison",
        required_attrs=("friendly_result", "device_list"),
        callable_attrs=("refresh",),
        smoke_tools=("list_devices",),
    ),
    ModuleContract(
        "plugins",
        "Plugins",
        required_attrs=("plugins_host", "refresh_btn"),
        callable_attrs=("refresh", "_toggle"),
        notes="Écosystème plugins tiers (V140)",
    ),
    ModuleContract(
        "system",
        "Système",
        required_attrs=("global_label", "peer_card"),
        callable_attrs=("refresh",),
        notes="Observabilité 2 nœuds (V145)",
    ),
    ModuleContract(
        "pentest_hub",
        "Pentest Hub",
        callable_attrs=("refresh",),
        notes="Audit local — confirmation Trust=0",
    ),
    ModuleContract(
        "rag",
        "Documents RAG",
        required_attrs=("search_input", "search_results"),
        callable_attrs=("_search",),
        notes="Indexation et recherche sémantique locale",
    ),
)

_CONTRACT_BY_ID: dict[str, ModuleContract] = {c.app_id: c for c in MODULE_CONTRACTS}


def get_contract(app_id: str) -> ModuleContract | None:
    return _CONTRACT_BY_ID.get((app_id or "").strip().lower())


def all_app_ids() -> tuple[str, ...]:
    return tuple(c.app_id for c in MODULE_CONTRACTS)
