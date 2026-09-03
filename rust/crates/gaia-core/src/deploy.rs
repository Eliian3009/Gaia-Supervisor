//! Deploy & Fleet — lecture seule : inventaire des binaires construits et
//! des cibles Mini-PC déclarées. Aucun déploiement automatique : toute
//! action d'envoi exige un jeton Trust=0 (incrément suivant).

use serde::{Deserialize, Serialize};

/// Horodatage RFC3339 sans dépendre de chrono côté consommateurs.
pub fn now_rfc3339() -> String {
    chrono::Utc::now().to_rfc3339()
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct BuildArtifact {
    pub name: String,
    pub path: String,
    pub size_mb: Option<f64>,
    pub built_at: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct FleetTarget {
    pub name: String,
    pub host: String,
    pub reachable_hint: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DeployInventory {
    pub artifacts: Vec<BuildArtifact>,
    pub fleet_targets: Vec<FleetTarget>,
    pub source: String,
    pub collected_at: String,
    /// Toujours false ici : le déploiement effectif n'est pas implémenté.
    pub deploy_implemented: bool,
}

/// Inventorie les artefacts de build locaux (target/release/*.exe ou binaire).
pub fn scan_build_artifacts(target_dir: &std::path::Path) -> Vec<BuildArtifact> {
    let mut out = Vec::new();
    if let Ok(entries) = std::fs::read_dir(target_dir) {
        for e in entries.flatten() {
            let p = e.path();
            let is_bin = p.is_file()
                && p.extension()
                    .map(|x| x == "exe" || x.is_empty())
                    .unwrap_or(false);
            if !is_bin {
                continue;
            }
            // Exclure les artefacts intermédiaires (deps, build scripts)
            let name = p
                .file_name()
                .map(|s| s.to_string_lossy().to_string())
                .unwrap_or_default();
            if name.contains("build_script") || name.starts_with('{') {
                continue;
            }
            let meta = e.metadata().ok();
            out.push(BuildArtifact {
                name,
                path: p.to_string_lossy().to_string(),
                size_mb: meta.as_ref().map(|m| m.len() as f64 / 1_048_576.0),
                built_at: meta.and_then(|m| {
                    m.modified()
                        .ok()
                        .map(|t| chrono::DateTime::<chrono::Utc>::from(t).to_rfc3339())
                }),
            });
        }
    }
    out.sort_by(|a, b| a.name.cmp(&b.name));
    out
}

/// Cibles Fleet déclarées dans gaia.json (racine dépôt) — lecture seule.
pub fn scan_fleet_targets(config_path: &std::path::Path) -> Vec<FleetTarget> {
    let Ok(content) = std::fs::read_to_string(config_path) else {
        return Vec::new();
    };
    // Format minimal attendu : lignes "fleet = nom@host" (tolérant).
    content
        .lines()
        .filter_map(|l| {
            let l = l.trim();
            let rest = l
                .strip_prefix("fleet")?
                .trim()
                .strip_prefix('=')?
                .trim()
                .to_string();
            let (name, host) = rest.split_once('@')?;
            Some(FleetTarget {
                name: name.trim().to_string(),
                host: host.trim().trim_matches('"').to_string(),
                reachable_hint: None, // jamais de ping automatique ici
            })
        })
        .collect()
}
