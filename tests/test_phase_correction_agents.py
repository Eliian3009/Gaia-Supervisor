"""Tests orchestrateur phases correction."""
from __future__ import annotations

from core.phase_correction_agents import CORRECTION_PHASES, phase_ids
from core.module_validation import MODULE_CONTRACTS, all_app_ids


def test_six_phases_defined():
    assert len(CORRECTION_PHASES) == 6
    assert phase_ids() == ("phase0", "phase1", "phase2", "phase3", "phase4", "phase5")


def test_each_phase_has_steps():
    for phase in CORRECTION_PHASES:
        assert phase.steps, phase.phase_id
        assert phase.agent
        assert phase.limits


def test_module_contracts_count():
    from apps.registry import APP_COUNT
    assert len(MODULE_CONTRACTS) == APP_COUNT
    assert len(all_app_ids()) == APP_COUNT
