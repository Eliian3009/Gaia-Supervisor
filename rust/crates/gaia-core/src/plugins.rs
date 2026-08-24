//! Plugins registry — lecture seule des manifests plugins/manifest.json.
//! Aucune exécution de plugin : seul le manifest est lu et typé.

use serde::{Deserialize, Serialize};
use std::path::Path;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct PluginManifest {
    pub name: String,
    pub version: String,
    pub description: String,
    pub author: Option<String>,
    pub license: Option<String>,
    pub permissions: Vec<String>,
    pub entry: String,
    pub tools: Vec<String>,
    /// Toujours false : l'exécution de plugins Python n'est pas implémentée
    /// dans le runtime Rust — affiché véridiquement.
    pub executable_in_rust_runtime: bool,
}

/// Lit un manifest de plugin. Retourne le manifest avec le flag honnête.
pub fn load_manifest(path: &Path) -> Result<PluginManifest, String> {
    let content = std::fs::read_to_string(path).map_err(|e| format!("Lecture impossible : {e}"))?;
    #[derive(Deserialize)]
    struct Raw {
        name: String,
        version: String,
        #[serde(default)]
        description: String,
        #[serde(default)]
        author: Option<String>,
        #[serde(default)]
        license: Option<String>,
        #[serde(default)]
        permissions: Vec<String>,
        entry: String,
        #[serde(default)]
        tools: Vec<String>,
    }
    let raw: Raw = serde_json::from_str(&content).map_err(|e| format!("JSON invalide : {e}"))?;
    Ok(PluginManifest {
        name: raw.name,
        version: raw.version,
        description: raw.description,
        author: raw.author,
        license: raw.license,
        permissions: raw.permissions,
        entry: raw.entry,
        tools: raw.tools,
        // Vérité : aucun moteur d'exécution Python dans le runtime Rust.
        executable_in_rust_runtime: false,
    })
}

/// Liste les plugins en scannant plugins/*/manifest.json et plugins/manifest.json.
pub fn list_plugins(plugins_dir: &Path) -> Vec<PluginManifest> {
    let mut out = Vec::new();

    // Manifest à la racine (plugin unique historique)
    let flat = plugins_dir.join("manifest.json");
    if flat.is_file() {
        if let Ok(m) = load_manifest(&flat) {
            out.push(m);
            return out;
        }
    }

    // Sinon scan des sous-dossiers
    if let Ok(entries) = fs::read_dir(plugins_dir) {
        for e in entries.flatten() {
            let mf = e.path().join("manifest.json");
            if mf.is_file() {
                if let Ok(m) = load_manifest(&mf) {
                    out.push(m);
                }
            }
        }
    }
    out.sort_by(|a, b| a.name.cmp(&b.name));
    out
}

use std::fs;
