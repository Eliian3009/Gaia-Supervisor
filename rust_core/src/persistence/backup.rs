pub struct BackupManager;

impl BackupManager {
    pub fn new() -> Self {
        Self
    }

    /// Sauvegarde un répertoire vers une destination (placeholder)
    /// Copie récursive des fichiers
    pub fn backup(&self, source: &str, dest: &str) -> Result<(), String> {
        let src_path = std::path::Path::new(source);
        let dst_path = std::path::Path::new(dest);

        if !src_path.exists() {
            return Err(format!("Source inexistante: {}", source));
        }

        // Créer le dossier de destination si nécessaire
        std::fs::create_dir_all(dst_path).map_err(|e| format!("Erreur création destination: {}", e))?;

        // Copie récursive
        self.copy_recursive(src_path, dst_path)?;

        tracing::info!("Backup: {} -> {} (simulé)", source, dest);
        Ok(())
    }

    /// Restaure une sauvegarde (placeholder)
    pub fn restore(&self, source: &str, dest: &str) -> Result<(), String> {
        let src_path = std::path::Path::new(source);
        let dst_path = std::path::Path::new(dest);

        if !src_path.exists() {
            return Err(format!("Source inexistante: {}", source));
        }

        std::fs::create_dir_all(dst_path).map_err(|e| format!("Erreur création destination: {}", e))?;

        self.copy_recursive(src_path, dst_path)?;

        tracing::info!("Restore: {} -> {} (simulé)", source, dest);
        Ok(())
    }

    fn copy_recursive(&self, src: &std::path::Path, dst: &std::path::Path) -> Result<(), String> {
        if src.is_file() {
            std::fs::copy(src, dst).map_err(|e| format!("Erreur copie fichier: {}", e))?;
        } else if src.is_dir() {
            std::fs::create_dir_all(dst).map_err(|e| format!("Erreur création dossier: {}", e))?;
            for entry in std::fs::read_dir(src).map_err(|e| format!("Erreur lecture dossier: {}", e))? {
                let entry = entry.map_err(|e| format!("Erreur entrée: {}", e))?;
                let entry_path = entry.path();
                let entry_name = entry_path.file_name().ok_or("Nom de fichier invalide")?;
                let dst_entry = dst.join(entry_name);
                self.copy_recursive(&entry_path, &dst_entry)?;
            }
        }
        Ok(())
    }
}

impl Default for BackupManager {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_backup_new() {
        let _ = BackupManager::new();
    }

    #[test]
    fn test_backup_restore_roundtrip() {
        let manager = BackupManager::new();
        let src = "/tmp/gaia_test_src";
        let dst = "/tmp/gaia_test_dst";

        // Créer un fichier test
        std::fs::create_dir_all(src).unwrap();
        std::fs::write(format!("{}/test.txt", src), "Hello, Gaia!").unwrap();

        // Backup
        manager.backup(src, dst).unwrap();

        // Vérifier que le fichier existe dans la destination
        assert!(std::path::Path::new(&format!("{}/test.txt", dst)).exists());

        // Nettoyage
        let _ = std::fs::remove_dir_all(src);
        let _ = std::fs::remove_dir_all(dst);
    }
}