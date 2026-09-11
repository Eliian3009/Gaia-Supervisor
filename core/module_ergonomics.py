"""Comparaison ergonomique des modules — usage simple vs expert."""
from __future__ import annotations

from dataclasses import dataclass

from apps.registry import EXPERT_NAV_GROUPS, get_app
from core.agents import agent_for_app


@dataclass(frozen=True)
class SimpleAction:
    """Action principale affichée en gros bouton."""

    label: str
    hint: str  # phrase chat alternative


@dataclass(frozen=True)
class ModuleErgonomics:
    app_id: str
    tier: str  # quotidien | creer | communication | maison | avance | technique
    tier_label: str
    complexity: int  # 1 (facile) → 5 (expert)
    chat_first: bool
    clicks_typical: int
    simple_summary: str
    primary_actions: tuple[SimpleAction, ...]
    advanced_hidden: tuple[str, ...]
    screen: str


def _tier_meta() -> dict[str, tuple[str, str]]:
    return {
        "quotidien": ("🟢 Quotidien", "Chat ou 1–2 clics — idéal famille"),
        "creer": ("🎨 Créer", "Créativité — 2–3 clics"),
        "communication": ("📬 Communication", "Confirmation requise (Trust)"),
        "maison": ("🏠 Maison", "Environnement & capteurs"),
        "avance": ("🚀 Avancé", "Autopilot recommandé"),
        "technique": ("🔧 Technique", "Réservé IT / développeurs"),
    }


_MODULES: tuple[ModuleErgonomics, ...] = (
    ModuleErgonomics(
        "cube", "quotidien", "🟢 Quotidien", 1, True, 0,
        "Tout depuis le chat — pas de module à ouvrir.",
        (SimpleAction("Parler", "Que peux-tu faire ?"), SimpleAction("Ambiance", "Choisir une ambiance")),
        (),
        "screenshots/01-fenetre-mode-simple.png",
    ),
    ModuleErgonomics(
        "chat", "quotidien", "🟢 Quotidien", 1, True, 0,
        "Langage naturel — Ga-ia route vers les bons outils.",
        (SimpleAction("Envoyer", "Posez votre question"),),
        ("Terminal", "JSON brut"),
        "../validation/screenshots/chat.png",
    ),
    ModuleErgonomics(
        "gaia_hub", "quotidien", "🟢 Quotidien", 1, True, 0,
        "Chat, modèle et mode auto — tout depuis un seul écran.",
        (SimpleAction("Parler", "Posez votre question"), SimpleAction("Auto", "Mode auto activé")),
        (),
        "screenshots/gaia-hub.png",
    ),
    ModuleErgonomics(
        "creation_hub", "creer", "🎨 Créer", 2, True, 2,
        "Photo, vidéo, musique et retouches — réglages R18 et qualité.",
        (SimpleAction("Créer", "Génère une image"), SimpleAction("Retravailler", "Reprends ma dernière création")),
        ("HF cloud",),
        "screenshots/creation-hub.png",
    ),
    ModuleErgonomics(
        "connection_hub", "maison", "🏠 Maison", 2, False, 2,
        "Wi-Fi, Bluetooth et USB — connexion et appairage assistés.",
        (SimpleAction("Scanner", "Scanne le wifi"), SimpleAction("USB", "Analyse les périphériques USB")),
        ("Reprogrammation caméra",),
        "screenshots/connection-hub.png",
    ),
    ModuleErgonomics(
        "settings", "communication", "📬 Communication", 2, False, 2,
        "Synchronise courriel, agenda, contacts et métadonnées.",
        (SimpleAction("Sync", "Synchronise mes comptes"),),
        ("OAuth avancé",),
        "screenshots/settings.png",
    ),
    ModuleErgonomics(
        "notes", "quotidien", "🟢 Quotidien", 2, True, 2,
        "Bloc-notes local — Office 365 à venir.",
        (SimpleAction("Noter", "Ajoute une note"),),
        ("Office 365",),
        "screenshots/notes.png",
    ),
    ModuleErgonomics(
        "contacts", "quotidien", "🟢 Quotidien", 2, True, 2,
        "Carnet d'adresses — sync via Paramètres.",
        (SimpleAction("Ajouter", "Ajoute un contact"),),
        (),
        "screenshots/contacts.png",
    ),
    ModuleErgonomics(
        "agenda", "quotidien", "🟢 Quotidien", 2, True, 2,
        "Ajouter une tâche en 2 clics — ou via le chat.",
        (
            SimpleAction("Ajouter", "Ajoute rendez-vous 14h"),
            SimpleAction("Lister", "Montre mon agenda"),
            SimpleAction("Résumé", "Overview de ma journée"),
        ),
        ("Brut JSON",),
        "screenshots/06-mode-expert-agenda.png",
    ),
    ModuleErgonomics(
        "files", "quotidien", "🟢 Quotidien", 2, True, 2,
        "Posez une question sur vos documents indexés.",
        (
            SimpleAction("Chercher", "Cherche budget dans mes docs"),
            SimpleAction("Indexer", "Indexe mes fichiers"),
        ),
        ("OCR HF", "Snapshots"),
        "../validation/screenshots/files.png",
    ),
    ModuleErgonomics(
        "knowledge", "quotidien", "🟢 Quotidien", 1, True, 1,
        "Centre d'intelligence — ajouter, indexer et chercher dans le savoir.",
        (
            SimpleAction("Ajouter", "Ajoute au savoir que…"),
            SimpleAction("Chercher", "Cherche dans le savoir"),
            SimpleAction("Indexer", "Indexe le savoir"),
        ),
        (),
        "../validation/screenshots/minimal-ui/03-minimal-centre-intelligence.png",
    ),
    ModuleErgonomics(
        "dreams", "creer", "🎨 Créer", 2, True, 2,
        "Rêver puis illustrer — créatif et visuel.",
        (
            SimpleAction("Rêver", "Génère un rêve"),
            SimpleAction("Dernier", "Montre le dernier rêve"),
            SimpleAction("Illustrer", "Illustre le rêve"),
        ),
        ("Image HF", "Édit HF", "Historique long"),
        "../validation/screenshots/dreams.png",
    ),
    ModuleErgonomics(
        "studio3d", "creer", "🎨 Créer", 3, True, 2,
        "Décrivez l'objet → STL ou code Unreal via Hermes.",
        (
            SimpleAction("Générer STL", "Objet 3D : une tasse"),
        ),
        ("Mesh HF",),
        "../validation/screenshots/studio3d.png",
    ),
    ModuleErgonomics(
        "imagegen", "creer", "🎨 Créer", 2, True, 2,
        "Génération d'images avec presets qualité.",
        (
            SimpleAction("Générer", "Génère une image de…"),
            SimpleAction("Presets", "Qualité cinéma"),
        ),
        ("Seed lock",),
        "../validation/screenshots/imagegen.png",
    ),
    ModuleErgonomics(
        "unreal", "creer", "🎨 Créer", 4, False, 3,
        "Pilotage Unreal Engine via Hermes — confirm Trust=0.",
        (
            SimpleAction("Statut", "Statut Unreal"),
            SimpleAction("Générer C++", "Génère code UE"),
        ),
        ("Build", "Remote call"),
        "../validation/screenshots/unreal.png",
    ),
    ModuleErgonomics(
        "voice", "quotidien", "🟢 Quotidien", 2, True, 1,
        "Ga-ia parle — texte → voix.",
        (SimpleAction("Parler", "Dis bonjour Gaia"),),
        ("STT HF",),
        "../validation/screenshots/voice.png",
    ),
    ModuleErgonomics(
        "vision", "maison", "🏠 Maison", 2, True, 1,
        "Caméra live — mode simple intégré.",
        (
            SimpleAction("Caméras", "Liste les caméras"),
            SimpleAction("Présence", "Statut présence"),
        ),
        ("Scène HF",),
        "../validation/screenshots/vision.png",
    ),
    ModuleErgonomics(
        "mail", "communication", "📬 Communication", 3, False, 4,
        "Brouillon puis confirmation obligatoire.",
        (
            SimpleAction("Brouillon", "Rédige un mail"),
            SimpleAction("Boîte", "Liste mes messages"),
        ),
        ("OAuth config", "Graph avancé"),
        "../validation/screenshots/mail.png",
    ),
    ModuleErgonomics(
        "network", "communication", "📬 Communication", 3, False, 3,
        "Scanner puis connecter — confirmation Wi-Fi.",
        (
            SimpleAction("Scanner", "Scanne le Wi-Fi"),
            SimpleAction("Connecter", "Connecte au réseau"),
        ),
        ("Forcer", "Brut", "Trust toggle"),
        "screenshots/05-mode-expert-reseau.png",
    ),
    ModuleErgonomics(
        "home", "maison", "🏠 Maison", 2, True, 2,
        "Lister puis allumer/éteindre explicitement.",
        (
            SimpleAction("Lister", "Liste domotique"),
            SimpleAction("Basculer", "Allume le salon"),
        ),
        (),
        "../validation/screenshots/home.png",
    ),
    ModuleErgonomics(
        "sense", "maison", "🏠 Maison", 3, True, 2,
        "Présence pièce sans caméra (ESP32).",
        (SimpleAction("Présence", "Y a-t-il quelqu'un ?"),),
        ("Claim check", "Monitor"),
        "../validation/screenshots/sense.png",
    ),
    ModuleErgonomics(
        "world", "quotidien", "🟢 Quotidien", 1, True, 1,
        "Brief actualités en un clic.",
        (SimpleAction("Brief", "Brief monde"),),
        ("Cache JSON",),
        "../validation/screenshots/world.png",
    ),
    ModuleErgonomics(
        "autopilot", "avance", "🚀 Avancé", 4, False, 3,
        "File d'objectifs — activer consciemment.",
        (
            SimpleAction("Activer", "Mode autonome"),
            SimpleAction("Objectif", "Enqueue goal"),
        ),
        ("Kill", "Audit JSON"),
        "screenshots/03-mode-simple-autopilot.png",
    ),
    ModuleErgonomics(
        "skills", "avance", "🚀 Avancé", 2, True, 1,
        "Catalogue local — le chat exécute.",
        (SimpleAction("Lister", "Liste les skills"),),
        ("ADHD mode",),
        "../validation/screenshots/skills.png",
    ),
    ModuleErgonomics(
        "fleet", "avance", "🚀 Avancé", 5, False, 4,
        "Agents parallèles — Autopilot obligatoire.",
        (SimpleAction("Enqueue", "Lance une flotte"),),
        ("Try spawn",),
        "../validation/screenshots/fleet.png",
    ),
    ModuleErgonomics(
        "deploy", "avance", "🚀 Avancé", 5, False, 4,
        "Deploy SSH — IT uniquement.",
        (SimpleAction("Statut", "Statut deploy"),),
        ("Try deploy",),
        "../validation/screenshots/deploy.png",
    ),
    ModuleErgonomics(
        "terminal", "technique", "🔧 Technique", 5, False, 2,
        "Outils bruts — JSON — anti-RCE.",
        (SimpleAction("Exécuter", "!outil args"),),
        ("Mutations",),
        "../validation/screenshots/terminal.png",
    ),
    ModuleErgonomics(
        "codegraph", "technique", "🔧 Technique", 4, False, 2,
        "Impact code avant merge.",
        (SimpleAction("Impact", "Impact radius"),),
        ("Build graphe",),
        "../validation/screenshots/codegraph.png",
    ),
    ModuleErgonomics(
        "health", "technique", "🔧 Technique", 2, True, 1,
        "Diagnostic PC en un clic.",
        (SimpleAction("Diagnostiquer", "Diagnostique mon PC"),),
        ("Telemetry", "Stack OS"),
        "../validation/screenshots/health.png",
    ),
    ModuleErgonomics(
        "github", "technique", "🔧 Technique", 2, True, 2,
        "Recherche repos publics.",
        (SimpleAction("Chercher", "Cherche repos RAG"),),
        (),
        "../validation/screenshots/github.png",
    ),
    ModuleErgonomics(
        "plugins", "quotidien", "📅 Quotidien", 1, True, 6,
        "Écosystème open-source : plugins tiers (V140).",
        (SimpleAction("Charger", "Charge le plugin meteo_plugin"),),
        ("Manifest", "Sandbox"),
        "../validation/screenshots/plugins.png",
    ),
    ModuleErgonomics(
        "system", "technique", "🔧 Technique", 1, True, 6,
        "Observabilité locale : services, latences, nœud distant (V145).",
        (SimpleAction("Actualiser", "État du système"),),
        ("Observabilité", "Pair"),
        "../validation/screenshots/system.png",
    ),
    ModuleErgonomics(
        "pentest_hub", "technique", "🔧 Technique", 4, False, 3,
        "Outils d'audit local — confirmation Trust requise.",
        (SimpleAction("Actualiser", "Ouvre le hub d'audit"),),
        ("Exploit", "Bruteforce"),
        "../validation/screenshots/pentest_hub.png",
    ),
    ModuleErgonomics(
        "rag", "quotidien", "🟢 Quotidien", 2, True, 2,
        "Indexez et interrogez vos documents en local.",
        (SimpleAction("Chercher", "Cherche dans mes documents"), SimpleAction("Indexer", "Indexe un document")),
        ("Embeddings cloud",),
        "../validation/screenshots/rag.png",
    ),
)

_BY_ID = {m.app_id: m for m in _MODULES}


def list_ergonomics() -> tuple[ModuleErgonomics, ...]:
    return _MODULES


def get_ergonomics(app_id: str) -> ModuleErgonomics | None:
    return _BY_ID.get((app_id or "").strip().lower())


def compare_by_tier() -> dict[str, list[ModuleErgonomics]]:
    out: dict[str, list[ModuleErgonomics]] = {}
    for m in _MODULES:
        out.setdefault(m.tier, []).append(m)
    return out


def tier_info(tier: str) -> tuple[str, str]:
    return _tier_meta().get(tier, (tier, ""))


def agent_id_for_module(app_id: str) -> str:
    """Agent UI responsable du module (aligné core/agents/)."""
    return agent_for_app(app_id).id


def modules_by_agent() -> dict[str, list[ModuleErgonomics]]:
    """Modules regroupés par agent UI."""
    out: dict[str, list[ModuleErgonomics]] = {}
    for m in _MODULES:
        aid = agent_id_for_module(m.app_id)
        out.setdefault(aid, []).append(m)
    return out


def comparison_matrix() -> list[dict]:
    """Lignes pour tableau PDF."""
    rows: list[dict] = []
    for m in _MODULES:
        app = get_app(m.app_id)
        rows.append({
            "id": m.app_id,
            "title": app.title if app else m.app_id,
            "icon": app.icon if app else "□",
            "tier": m.tier_label,
            "agent": agent_id_for_module(m.app_id),
            "complexity": m.complexity,
            "chat": "✓" if m.chat_first else "—",
            "clicks": m.clicks_typical,
            "summary": m.simple_summary,
            "actions": " · ".join(a.label for a in m.primary_actions[:3]),
            "screen": m.screen,
        })
    return rows


def nav_groups_simple() -> list[tuple[str, str, tuple[str, ...]]]:
    """Groupes sidebar avec libellé court pour mode simple."""
    out: list[tuple[str, str, tuple[str, ...]]] = []
    for title, ids in EXPERT_NAV_GROUPS:
        short = title.split(" ", 1)[-1] if " " in title else title
        emoji = title.split(" ", 1)[0]
        out.append((emoji, short, tuple(ids)))
    return out
