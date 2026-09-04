//! Autopilot : planification typée, jamais d'exécution automatique.

use gaia_core::autopilot::{plan, StepKind};

#[test]
fn plans_local_only_steps_for_a_readonly_goal() {
    let p = plan("vérifier l'état réseau").expect("plan ok");
    // Toujours au moins 2 étapes (état des lieux + rapport).
    assert!(p.steps.len() >= 2);
    assert!(
        p.steps
            .iter()
            .all(|s| s.kind != StepKind::NeedsConfirmation),
        "objectif lecture seule ne doit exiger aucune confirmation"
    );
}

#[test]
fn external_actions_are_flagged_needs_confirmation() {
    let p = plan("envoyer le mail et push sur deploy").expect("plan ok");
    assert!(p.needs_confirmation_count > 0);
    assert!(p
        .steps
        .iter()
        .any(|s| s.kind == StepKind::NeedsConfirmation));
}

#[test]
fn empty_goal_is_refused() {
    assert!(plan("   ").is_err());
}
