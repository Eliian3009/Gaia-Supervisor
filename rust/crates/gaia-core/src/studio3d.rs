//! 3D / Unreal — pont de fichiers en lecture seule.
//!
//! Inventorie les projets Unreal détectés (fichiers .uproject dans les
//! emplacements standards) et les exports 3D locaux (.fbx/.obj/.gltf).
//! Aucune écriture dans les projets, aucun lancement d'éditeur.

use serde::{Deserialize, Serialize};
use std::fs;
use std::path::{Path, PathBuf};

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct UprojectEntry {
    pub name: String,
    pub path: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct MeshExport {
    pub path: String,
    pub format: String, // fbx | obj | gltf | glb
    pub size_mb: Option<f64>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct Studio3DReport {
    pub uprojects: Vec<UprojectEntry>,
    pub mesh_exports: Vec<MeshExport>,
    pub searched_locations: Vec<String>,
    pub source: String,
    pub collected_at: String,
    /// Pont éditeur automatisé : non implémenté — véridique.
    pub editor_bridge_implemented: bool,
}

fn find_uprojects(dir: &Path, depth: u32, out: &mut Vec<UprojectEntry>) {
    if depth > 2 || !dir.is_dir() {
        return;
    }
    let Ok(entries) = fs::read_dir(dir) else {
        return;
    };
    for e in entries.flatten() {
        let p = e.path();
        if p.is_dir() {
            find_uprojects(&p, depth + 1, out);
        } else if p.extension().map(|x| x == "uproject").unwrap_or(false) {
            out.push(UprojectEntry {
                name: p
                    .file_stem()
                    .map(|s| s.to_string_lossy().to_string())
                    .unwrap_or_default(),
                path: p.to_string_lossy().to_string(),
            });
        }
    }
}

fn find_mesh_exports(dir: &Path, depth: u32, out: &mut Vec<MeshExport>) {
    if depth > 2 || !dir.is_dir() {
        return;
    }
    let Ok(entries) = fs::read_dir(dir) else {
        return;
    };
    for e in entries.flatten() {
        let p = e.path();
        if p.is_dir() {
            find_mesh_exports(&p, depth + 1, out);
        } else if let Some(ext) = p.extension() {
            let ext = ext.to_string_lossy().to_lowercase();
            if matches!(ext.as_str(), "fbx" | "obj" | "gltf" | "glb") {
                let size_mb = e.metadata().ok().map(|m| m.len() as f64 / 1_048_576.0);
                out.push(MeshExport {
                    path: p.to_string_lossy().to_string(),
                    format: ext,
                    size_mb,
                });
            }
        }
    }
}

/// Scanne les emplacements standards Windows pour projets Unreal et exports.
pub fn scan_studio3d() -> Studio3DReport {
    let home = std::env::var("USERPROFILE")
        .or_else(|_| std::env::var("HOME"))
        .unwrap_or_default();
    let mut locations = Vec::new();
    let mut uprojects = Vec::new();
    let mut mesh_exports = Vec::new();

    let candidates = [
        PathBuf::from(format!("{home}/Documents/Unreal Projects")),
        PathBuf::from("C:/Unreal Projects"),
        PathBuf::from(format!("{home}/Documents/meshes")),
        PathBuf::from(format!("{home}/Desktop")),
    ];

    for c in &candidates {
        locations.push(c.to_string_lossy().to_string());
        find_uprojects(c, 0, &mut uprojects);
        find_mesh_exports(c, 0, &mut mesh_exports);
    }

    Studio3DReport {
        uprojects,
        mesh_exports,
        searched_locations: locations,
        source: "studio3d-file-bridge".to_string(),
        collected_at: chrono::Utc::now().to_rfc3339(),
        editor_bridge_implemented: false,
    }
}
