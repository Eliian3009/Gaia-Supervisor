"""Agent 1 — Savoir (mémoire, RAG, documents)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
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
)

# Routage chat → app (priorité décroissante dans l'agent)
APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("fichier", "rag", "document", "savoir", "indexe"), "knowledge"),
    (("fichiers", "docs", "corpus"), "files"),
)
