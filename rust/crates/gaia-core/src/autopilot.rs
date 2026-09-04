//! Autopilot contrôlé — planificateur local à périmètre fermé.
//!
//! L'autopilot PROPOSE des actions (steps) issues d'un objectif utilisateur,
//! mais n'en exécute AUCUNE lui-même : chaque étape doit passer par le même
//! pipeline Trust=0 que les actions manuelles. Par défaut il ne fait que
//! planifier et rendre compte.

use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum StepKind {
    /// Recherche locale (toujours autorisée, lecture seule).
    LocalSearch,
    /// Lecture de télémétrie (toujours autorisée).
    TelemetryRead,
    /// Toute action mutante ou externe : REQUIERT confirmation Trust=0
    /// avant exécution — l'autopilot ne fait que la proposer.
    NeedsConfirmation,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct AutopilotStep {
    pub index: u32,
    pub kind: StepKind,
    pub description: String,
    pub status: String, // "propose" | "fait" | "refuse"
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct AutopilotPlan {
    pub goal: String,
    pub created_at: String,
    pub steps: Vec<AutopilotStep>,
    /// Nombre d'étapes qui nécessiteraient une confirmation humaine.
    pub needs_confirmation_count: u32,
}

/// Planifie localement un objectif en étapes typées. Décomposition par
/// règles simples (mots-clés) — aucun appel IA distant sans Trust=0.
pub fn plan(goal: &str) -> Result<AutopilotPlan, String> {
    let g = goal.trim();
    if g.is_empty() {
        return Err("Objectif vide".to_string());
    }

    let lower = g.to_lowercase();
    let mut steps: Vec<AutopilotStep> = Vec::new();
    let mut push = |kind: StepKind, desc: String| {
        let idx = steps.len() as u32 + 1;
        steps.push(AutopilotStep {
            index: idx,
            kind,
            description: desc,
            status: "propose".to_string(),
        });
    };

    // Étape 0 universelle : état des lieux local (lecture seule).
    push(
        StepKind::TelemetryRead,
        "Relever l'état système et réseau local".to_string(),
    );

    if lower.contains("réseau") || lower.contains("reseau") || lower.contains("network") {
        push(
            StepKind::LocalSearch,
            "Diagnostic profond réseau (lecture seule)".to_string(),
        );
    }
    if lower.contains("note") {
        push(
            StepKind::LocalSearch,
            "Rechercher dans les notes locales".to_string(),
        );
    }
    if lower.contains("image") || lower.contains("dessin") || lower.contains("génère") {
        push(
            StepKind::NeedsConfirmation,
            "Générer une image via ComfyUI (confirmation requise si service externe)".to_string(),
        );
    }
    if lower.contains("envoi")
        || lower.contains("mail")
        || lower.contains("push")
        || lower.contains("deploy")
    {
        push(
            StepKind::NeedsConfirmation,
            "Action externe détectée : exigera un jeton Trust=0 lié à la cible".to_string(),
        );
    }

    // Toujours terminer par un compte-rendu local.
    push(
        StepKind::LocalSearch,
        "Rédiger le rapport d'exécution local".to_string(),
    );

    let needs_confirmation_count = steps
        .iter()
        .filter(|s| s.kind == StepKind::NeedsConfirmation)
        .count() as u32;

    Ok(AutopilotPlan {
        goal: g.to_string(),
        created_at: chrono::Utc::now().to_rfc3339(),
        steps,
        needs_confirmation_count,
    })
}
