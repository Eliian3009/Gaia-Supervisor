"""Agents spécialisés Gaia — routage par domaine.

Chaque agent possède un persona système, des mots-clés de détection
et une liste d'apps couvertes. Utilisé par gaia_chat et l'UI minimaliste.

Ordre UI (combo mode simple) — aligné sur EXPERT_NAV_GROUPS :
  auto → Savoir → Création → Quotidien → Vision → Système → Ops

Voir docs/EQUIPE-AGENTS.md pour la matrice complète agent ↔ apps ↔ sidebar.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

# Apps shell / navigation — pas d'agent dédié (routage auto)
_SHELL_APP_IDS = frozenset({"cube"})


@dataclass(frozen=True)
class SpecialistAgent:
    id: str
    label: str
    icon: str
    description: str
    keywords: tuple[str, ...] = ()
    app_ids: tuple[str, ...] = ()
    system_hint: str = ""


AGENTS: tuple[SpecialistAgent, ...] = (
    SpecialistAgent(
        "auto",
        "Ga-ia",
        "✨",
        "Route automatiquement vers le bon expert.",
        system_hint="Tu es Ga-ia, compagnon central. Délègue mentalement au bon domaine.",
    ),
    SpecialistAgent(
        "knowledge",
        "Savoir",
        "🧠",
        "Mémoire, documents, RAG, faits à retenir.",
        keywords=(
            "souviens", "mémorise", "memorise", "retiens", "savoir", "connaissance",
            "document", "rag", "indexe", "cherche dans", "apprends", "apprendre",
            "vault", "corpus", "fichier texte", "fichier", "indexer",
        ),
        app_ids=("files", "knowledge"),
        system_hint=(
            "Tu es l'agent Savoir. Tu gères la mémoire locale, l'indexation et la recherche. "
            "Propose d'ajouter au savoir ou d'indexer si pertinent."
        ),
    ),
    SpecialistAgent(
        "creative",
        "Création",
        "🎨",
        "Conversation, images, 3D, voix, rêves.",
        keywords=(
            "image", "dessine", "génère", "genere", "illustr", "3d", "stl", "rêve", "reve",
            "dream", "création", "creation", "photo", "rendu", "voix", "parle", "parler",
            "tts", "synthèse", "synthese", "micro", "discute", "chat",
        ),
        app_ids=("chat", "dreams", "studio3d", "voice", "imagegen"),
        system_hint=(
            "Tu es l'agent Création. Conversation, images, modèles 3D, voix et cycles oniriques."
        ),
    ),
    SpecialistAgent(
        "life",
        "Quotidien",
        "📅",
        "Agenda, mail, domotique, maison.",
        keywords=(
            "agenda", "rappel", "mail", "email", "courriel", "domotique", "maison",
            "lumière", "lumiere", "thermostat", "rendez-vous", "rendez vous",
        ),
        app_ids=("agenda", "mail", "home"),
        system_hint="Tu es l'agent Quotidien. Agenda, courriel et domotique Trust=0.",
    ),
    SpecialistAgent(
        "vision",
        "Vision",
        "👁",
        "Caméras, visages, présence, monde.",
        keywords=(
            "caméra", "camera", "visage", "face", "reconnais", "détecte", "detecte",
            "présence", "presence", "vision", "regarde", "monde", "world", "brief",
            "géopolit", "geopolit", "ruview", "sense",
        ),
        app_ids=("vision", "sense", "world"),
        system_hint=(
            "Tu es l'agent Vision. Caméras locales, reconnaissance faciale, "
            "présence RuView et briefs WorldMonitor."
        ),
    ),
    SpecialistAgent(
        "system",
        "Système",
        "⚙️",
        "Réseau, santé, cluster, diagnostic.",
        keywords=(
            "wifi", "réseau", "reseau", "bluetooth", "cluster", "diagnostic", "santé",
            "sante", "health", "ping", "noeud", "nœud", "ollama", "status",
        ),
        app_ids=("network", "health"),
        system_hint="Tu es l'agent Système. Réseau RJ45, diagnostics et cluster 2 nœuds.",
    ),
    SpecialistAgent(
        "ops",
        "Ops",
        "🚀",
        "Autopilot, déploiement, code, GitHub, terminal.",
        keywords=(
            "autopilot", "deploy", "déploie", "deploie", "github", "repo", "code",
            "fleet", "orca", "objectif", "goal", "terminal", "outil", "skill",
            "unreal", "hermes", "openship", "code graph", "blast",
        ),
        app_ids=(
            "autopilot", "deploy", "github", "fleet", "codegraph",
            "terminal", "skills", "unreal",
        ),
        system_hint=(
            "Tu es l'agent Ops. Autopilot, déploiement, outils développeur "
            "et pilotage Unreal × Hermes."
        ),
    ),
)

_BY_ID = {a.id: a for a in AGENTS}


def _build_app_agent_map() -> dict[str, str]:
    m: dict[str, str] = {}
    for agent in AGENTS:
        if agent.id == "auto":
            continue
        for app_id in agent.app_ids:
            m[app_id] = agent.id
    return m


APP_AGENT_MAP: dict[str, str] = _build_app_agent_map()


def list_agents() -> list[dict[str, str]]:
    return [
        {"id": a.id, "label": a.label, "icon": a.icon, "description": a.description}
        for a in AGENTS
    ]


def get_agent(agent_id: str) -> SpecialistAgent:
    return _BY_ID.get(agent_id) or _BY_ID["auto"]


def agent_for_app(app_id: str) -> SpecialistAgent:
    """Retourne l'agent couvrant une app (auto si shell ou inconnu)."""
    aid = APP_AGENT_MAP.get(app_id)
    if aid:
        return _BY_ID[aid]
    return _BY_ID["auto"]


def apps_for_agent(agent_id: str) -> tuple[str, ...]:
    agent = _BY_ID.get(agent_id)
    if agent is None or agent.id == "auto":
        return tuple(sorted(APP_AGENT_MAP))
    return agent.app_ids


def uncovered_app_ids(registry_ids: list[str] | None = None) -> list[str]:
    """Apps du registre sans agent dédié (hors shell cube)."""
    if registry_ids is None:
        from apps.registry import _APPS  # noqa: PLC0415 — évite import circulaire au boot

        registry_ids = [a.app_id for a in _APPS]
    return [
        aid for aid in registry_ids
        if aid not in _SHELL_APP_IDS and aid not in APP_AGENT_MAP
    ]


def detect_agent(text: str, forced: str | None = None) -> SpecialistAgent:
    """Détecte l'agent le plus pertinent (ou force un id)."""
    if forced and forced in _BY_ID:
        return _BY_ID[forced]
    low = (text or "").lower()
    best: Optional[SpecialistAgent] = None
    best_score = 0
    for agent in AGENTS:
        if agent.id == "auto":
            continue
        score = sum(1 for kw in agent.keywords if kw in low)
        if score > best_score:
            best_score = score
            best = agent
    return best or _BY_ID["auto"]


def system_prefix(agent: SpecialistAgent, extra: str = "") -> str:
    base = agent.system_hint or "Tu es Ga-ia, compagnon offline Gaia-Opal."
    parts = [
        base,
        "Cluster RJ45 : PC 10.0.0.1 + Mini-PC 10.0.0.2. 100 % offline. Trust=0 pour actions sensibles.",
        "Réponds en français, concis. Utilise les outils via <<TOOL:{\"name\":\"...\",\"args\":{...}}>> si nécessaire.",
    ]
    if extra:
        parts.append(extra)
    return " ".join(parts)
