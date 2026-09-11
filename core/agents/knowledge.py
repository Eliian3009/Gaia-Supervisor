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
    app_ids=("files", "knowledge", "rag"),
    system_hint=(
        "Tu gères la mémoire locale, l'indexation et la recherche en interne pour Ga-ia. "
        "Propose d'ajouter au savoir ou d'indexer si pertinent."
    ),
    ui_visible=False,
)

# Routage chat → app (priorité décroissante dans l'agent)
APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("rag", "documents rag", "indexation"), "rag"),
    (("fichier", "document", "savoir", "indexe"), "knowledge"),
    (("fichiers", "docs", "corpus"), "files"),
)
