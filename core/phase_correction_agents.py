"""Agents de correction par phase — observe → verify → capture.

Chaque phase regroupe des steps exécutables par `scripts/phase_correction_runner.py`.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PhaseStep:
    """Une étape de validation ou d'action."""

    name: str
    kind: str  # review | benchmark | pytest | script | screenshot
    target: str
    optional: bool = False


@dataclass(frozen=True)
class CorrectionPhase:
    """Phase de correction des limites."""

    phase_id: str
    version: str
    title: str
    agent: str
    limits: tuple[str, ...]
    steps: tuple[PhaseStep, ...] = field(default_factory=tuple)


CORRECTION_PHASES: tuple[CorrectionPhase, ...] = (
    CorrectionPhase(
        phase_id="phase0",
        version="v1.2.1",
        title="Stabilisation",
        agent="stabilisation",
        limits=(
            "Tests GUI incomplets",
            "Benchmark non validé",
            "Compagnon vivant",
            "Doc limites manquante",
        ),
        steps=(
            PhaseStep("review", "review", "scripts/review_loop.py"),
            PhaseStep("benchmark", "benchmark", "scripts/benchmark_loop.py", optional=True),
            PhaseStep("apps_smoke", "pytest", "tests/test_apps_smoke.py"),
            PhaseStep("modules_validation", "pytest", "tests/test_modules_validation.py"),
            PhaseStep("companion_vibes", "pytest", "tests/test_companion_vibes.py"),
            PhaseStep("oauth", "pytest", "tests/test_oauth_skeleton.py"),
            PhaseStep("manifest", "script", "scripts/agent_reorg_audit.py"),
        ),
    ),
    CorrectionPhase(
        phase_id="phase1",
        version="v1.3",
        title="Réel & matériel",
        agent="materiel",
        limits=(
            "Wi-Fi/BT simulation",
            "RuView SIM",
            "Deploy SIM",
            "Intégrations bridges",
        ),
        steps=(
            PhaseStep("network_bt", "pytest", "tests/test_network_bt_sim.py"),
            PhaseStep("integrations", "script", "test_integrations_smoke.py", optional=True),
            PhaseStep("loop2", "pytest", "tests/test_loop2_regressions.py"),
            PhaseStep("autopilot_e2e", "script", "test_autopilot_autonomous.py", optional=True),
            PhaseStep("bench_features", "script", "scripts/bench_features.py --no-qt"),
        ),
    ),
    CorrectionPhase(
        phase_id="phase2",
        version="v2.0-L6",
        title="Cloud opt-in HF Spaces",
        agent="hf_spaces",
        limits=(
            "OCR cloud opt-in",
            "Images HD HF",
            "STT/TTS cloud",
            "Mesh 3D HF",
        ),
        steps=(
            PhaseStep("hf_bridge", "pytest", "tests/test_hf_spaces_bridge.py"),
            PhaseStep("hf_tools", "pytest", "tests/test_hf_spaces_tools.py"),
            PhaseStep("hf_stack", "script", "scripts/gaia_spaces_stack.py"),
            PhaseStep("manifest_hf", "pytest", "tests/test_gaia_apps_manifest.py"),
        ),
    ),
    CorrectionPhase(
        phase_id="phase3",
        version="v2.0-2.1",
        title="LLM & mémoire",
        agent="llm_memoire",
        limits=(
            "Un seul modèle Ollama",
            "RAG limité",
            "Pas de Task Canvas",
            "Skills lecture seule",
        ),
        steps=(
            PhaseStep("v2_skeleton", "pytest", "tests/test_v2_skeleton.py"),
            PhaseStep("task_canvas", "pytest", "tests/test_task_canvas.py"),
            PhaseStep("skills", "pytest", "tests/test_skills_agent.py"),
            PhaseStep("nl_intents", "pytest", "tests/test_nl_intents.py"),
            PhaseStep("trace_export", "pytest", "tests/test_gaia_trace_export.py", optional=True),
        ),
    ),
    CorrectionPhase(
        phase_id="phase4",
        version="v2.2",
        title="Compagnon vivant",
        agent="compagnon",
        limits=(
            "Pas vidéo IA",
            "Pas app mobile",
            "Personnages locaux seulement",
            "Ambiances statiques",
        ),
        steps=(
            PhaseStep("companion", "pytest", "tests/test_companion_vibes.py"),
            PhaseStep("ui_mode", "pytest", "tests/test_ui_mode.py"),
            PhaseStep("friendly", "pytest", "tests/test_friendly_reply.py"),
            PhaseStep("capture_tuto", "screenshot", "scripts/capture_tuto_screenshots.py"),
            PhaseStep("capture_all", "screenshot", "scripts/capture_all_modules_screenshots.py"),
        ),
    ),
    CorrectionPhase(
        phase_id="phase5",
        version="v2.5",
        title="Entreprise & Trust",
        agent="entreprise",
        limits=(
            "Pas SSO",
            "Trust=0 chat",
            "Mail confirmation",
            "Pas RBAC",
        ),
        steps=(
            PhaseStep("review_fixes", "pytest", "tests/test_review_fixes.py"),
            PhaseStep("opal_plan", "pytest", "tests/test_opal_plan.py"),
            PhaseStep("oauth_ent", "pytest", "tests/test_oauth_skeleton.py"),
            PhaseStep("models", "pytest", "tests/test_models_coherence.py", optional=True),
        ),
    ),
)

_PHASE_BY_ID: dict[str, CorrectionPhase] = {p.phase_id: p for p in CORRECTION_PHASES}


def list_phases() -> tuple[CorrectionPhase, ...]:
    return CORRECTION_PHASES


def get_phase(phase_id: str) -> CorrectionPhase | None:
    return _PHASE_BY_ID.get((phase_id or "").strip().lower())


def phase_ids() -> tuple[str, ...]:
    return tuple(p.phase_id for p in CORRECTION_PHASES)
