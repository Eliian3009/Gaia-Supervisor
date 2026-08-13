"""Agent 5 — Système (réseau, santé, cluster)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "system",
    "Système",
    "⚙️",
    "Réseau, santé, cluster, diagnostic.",
    keywords=(
        "wifi", "réseau", "reseau", "bluetooth", "cluster", "diagnostic", "santé",
        "sante", "health", "ping", "noeud", "nœud", "ollama", "status",
    ),
    app_ids=("network", "health", "home"),
    system_hint="Tu es l'agent Système. Réseau RJ45, diagnostics et cluster 2 nœuds.",
    ui_visible=False,
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("wifi", "réseau", "reseau", "scan", "bluetooth", "bt "), "network"),
    (("santé", "sante", "health", "diagnose", "cluster", "status"), "health"),
)
