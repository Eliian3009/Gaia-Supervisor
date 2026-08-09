"""Agents spécialisés Gaia — routage par domaine.

Chaque agent possède un persona système, des mots-clés de détection
et une priorité d'intentions NL. Utilisé par gaia_chat et l'UI minimaliste.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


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
            "vault", "corpus", "fichier texte",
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
        "Images, 3D, rêves, illustration.",
        keywords=(
            "image", "dessine", "génère", "genere", "illustr", "3d", "stl", "rêve", "reve",
            "dream", "création", "creation", "photo", "rendu",
        ),
        app_ids=("imagegen", "studio3d", "dreams"),
        system_hint="Tu es l'agent Création. Images, modèles 3D et cycles oniriques.",
    ),
    SpecialistAgent(
        "system",
        "Système",
        "⚙️",
        "Réseau, santé, cluster, diagnostic.",
        keywords=(
            "wifi", "réseau", "reseau", "bluetooth", "cluster", "diagnostic", "santé",
            "sante", "health", "ping", "noeud", "nœud", "ollama",
        ),
        app_ids=("network", "health"),
        system_hint="Tu es l'agent Système. Réseau RJ45, diagnostics et cluster 2 nœuds.",
    ),
    SpecialistAgent(
        "vision",
        "Vision",
        "👁",
        "Caméras, visages, présence.",
        keywords=(
            "caméra", "camera", "visage", "face", "reconnais", "détecte", "detecte",
            "présence", "presence", "vision", "regarde",
        ),
        app_ids=("vision", "sense"),
        system_hint="Tu es l'agent Vision. Caméras locales et reconnaissance faciale.",
    ),
    SpecialistAgent(
        "life",
        "Quotidien",
        "📅",
        "Agenda, mail, domotique, maison.",
        keywords=(
            "agenda", "rappel", "mail", "email", "courriel", "domotique", "maison",
            "lumière", "lumiere", "thermostat",
        ),
        app_ids=("agenda", "mail", "home"),
        system_hint="Tu es l'agent Quotidien. Agenda, courriel et domotique Trust=0.",
    ),
    SpecialistAgent(
        "ops",
        "Ops",
        "🚀",
        "Autopilot, déploiement, code, GitHub.",
        keywords=(
            "autopilot", "deploy", "déploie", "deploie", "github", "repo", "code",
            "fleet", "orca", "objectif", "goal",
        ),
        app_ids=("autopilot", "deploy", "github", "fleet", "codegraph"),
        system_hint="Tu es l'agent Ops. Autopilot, déploiement et outils développeur.",
    ),
)

_BY_ID = {a.id: a for a in AGENTS}


def list_agents() -> list[dict[str, str]]:
    return [
        {"id": a.id, "label": a.label, "icon": a.icon, "description": a.description}
        for a in AGENTS
    ]


def get_agent(agent_id: str) -> SpecialistAgent:
    return _BY_ID.get(agent_id) or _BY_ID["auto"]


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
