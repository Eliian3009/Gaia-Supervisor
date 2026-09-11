"""Agent 6 — Ops (autopilot, deploy, dev, terminal)."""
from __future__ import annotations

from core.agents.types import SpecialistAgent

AGENT = SpecialistAgent(
    "ops",
    "Ops",
    "🚀",
    "Autopilot, déploiement, code, GitHub, terminal.",
    keywords=(
        "autopilot", "deploy", "déploie", "deploie", "github", "repo", "code",
        "fleet", "orca", "objectif", "goal", "terminal", "outil", "skill",
        "unreal", "hermes", "openship", "code graph", "blast",
        "pentest", "audit", "nmap",
    ),
    app_ids=(
        "autopilot", "deploy", "github", "fleet", "codegraph",
        "terminal", "skills", "unreal", "pentest_hub",
    ),
    system_hint=(
        "Tu es l'agent Ops. Autopilot, déploiement, outils développeur "
        "et pilotage Unreal × Hermes."
    ),
    ui_visible=False,
)

APP_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("autopilot", "autonomie", "goal ", "objectif"), "autopilot"),
    (("skill", "adhd"), "skills"),
    (("fleet", "orca", "worktree"), "fleet"),
    (("deploy", "openship", "déploie", "deploie"), "deploy"),
    (("github", "repo"), "github"),
    (("code graph", "blast", "impact"), "codegraph"),
    (("terminal", "outil"), "terminal"),
    (("unreal", "hermes"), "unreal"),
    (("pentest", "nmap", "audit", "intrusion"), "pentest_hub"),
)
