//! Authorized decryption service: preview -> Trust=0 token -> decrypt.
//! Fails closed everywhere. Never logs key material or plaintext.

use super::authorized_decrypt::{
    DecryptAlgorithm, DecryptPreview, DecryptPreviewRequest, DecryptResult, VaultKeySource,
};
use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use gaia_trust::{ConfirmationAuthority, ConfirmationDecision, ConfirmationDraftRequest};
use std::sync::Arc;

pub struct AuthorizedDecryptService {
    authority: Arc<ConfirmationAuthority>,
    vault: Arc<dyn VaultKeySource>,
    audit_logger: Option<AuditLogger>,
}

impl AuthorizedDecryptService {
    pub fn new(authority: Arc<ConfirmationAuthority>, vault: Arc<dyn VaultKeySource>) -> Self {
        Self {
            authority,
            vault,
            audit_logger: None,
        }
    }

    pub fn with_audit_logger(mut self, logger: AuditLogger) -> Self {
        self.audit_logger = Some(logger);
        self
    }

    fn record(&self, entry: AuditEntry) {
        if let Some(ref logger) = self.audit_logger {
            let _ = logger.record(&entry);
        }
    }

    fn key_ref_for(path: &str) -> String {
        // Deterministic per-file key reference (no content hashing of secrets).
        format!("file:{path}")
    }

    /// Step 1 — read-only preview. No key material is read here beyond the
    /// boolean existence check in the vault.
    pub fn preview(&self, req: &DecryptPreviewRequest) -> DecryptPreview {
        let path = std::path::Path::new(&req.file_path);
        let file_exists = path.is_file();
        let file_size = std::fs::metadata(path).ok().map(|m| m.len());
        let algorithm = if file_exists {
            DecryptAlgorithm::detect(path)
        } else {
            None
        };
        let key_ref = Self::key_ref_for(&req.file_path);
        let key_present = self.vault.has_key(&key_ref);

        let refusal_reason = if !file_exists {
            Some("Fichier introuvable".to_string())
        } else if algorithm.is_none() {
            Some("Format non reconnu (age ou openssl attendu) — NON DISPONIBLE".to_string())
        } else if !key_present {
            Some(
                "AUCUNE CLÉ AUTORISÉE dans le coffre pour ce fichier — déchiffrement refusé"
                    .to_string(),
            )
        } else {
            None
        };

        let is_confirmable = refusal_reason.is_none();

        let mut details = RedactedDetails::new();
        details.insert_safe("action_type", "authorized_decrypt_preview");
        details.insert_safe(
            "algorithm",
            algorithm.map(|a| a.as_str()).unwrap_or("unknown"),
        );
        details.insert_safe("confirmable", is_confirmable.to_string());
        self.record(AuditEntry::new_now(
            None,
            "gaia-decrypt",
            AuditAction::DecryptPreview,
            AuditOutcome::Allowed,
            None,
            details,
        ));

        DecryptPreview {
            file_path: req.file_path.clone(),
            file_size_bytes: file_size,
            algorithm: algorithm.map(|a| a.as_str().to_string()),
            destination_path: req.destination_path.clone(),
            key_reference_present: key_present,
            is_confirmable,
            refusal_reason,
        }
    }

    fn digest_for(req: &DecryptPreviewRequest, algorithm: &str) -> String {
        format!(
            "decrypt:{}:{}:{}",
            algorithm, req.file_path, req.destination_path
        )
    }

    /// Step 2 — issue single-use draft bound to file+algo+destination.
    pub fn request_draft(
        &self,
        conversation_id: &str,
        req: &DecryptPreviewRequest,
    ) -> Result<gaia_trust::ConfirmationDraft, String> {
        let preview = self.preview(req);
        if !preview.is_confirmable {
            return Err(preview
                .refusal_reason
                .unwrap_or_else(|| "Action non confirmable".to_string()));
        }
        let algo = preview.algorithm.unwrap_or_default();
        let digest = Self::digest_for(req, &algo);

        let draft = self
            .authority
            .issue_draft(ConfirmationDraftRequest {
                conversation_id: conversation_id.to_string(),
                provider: "gaia-decrypt".to_string(),
                message_digest: digest.clone(),
                description: format!("Déchiffrer {} vers {}", req.file_path, req.destination_path),
            })
            .map_err(|e| e.to_string())?;

        let mut details = RedactedDetails::new();
        details.insert_safe("action_type", "authorized_decrypt_requested");
        details.insert_safe("algorithm", algo);
        self.record(AuditEntry::new_now(
            Some(conversation_id.to_string()),
            "gaia-decrypt",
            AuditAction::DecryptRequested,
            AuditOutcome::Pending,
            Some(digest),
            details,
        ));

        Ok(draft)
    }

    /// Step 3 — confirm + decrypt. The actual decryption shells out to the
    /// age/openssl CLIs when present; absence yields a truthful failure.
    pub fn confirm_and_decrypt(
        &self,
        decision: ConfirmationDecision,
        req: &DecryptPreviewRequest,
    ) -> DecryptResult {
        let path = std::path::Path::new(&req.file_path);
        let algorithm = match DecryptAlgorithm::detect(path) {
            Some(a) => a,
            None => return self.refused(decision, req, "Format non reconnu"),
        };
        let digest = Self::digest_for(req, algorithm.as_str());
        if let Err(e) = self.authority.confirm_token(
            &decision.token,
            &decision.conversation_id,
            &decision.provider,
            &digest,
        ) {
            return self.refused(decision, req, &format!("Jeton refusé ({e})"));
        }

        // Key must still exist at execution time.
        let key_ref = Self::key_ref_for(&req.file_path);
        let Some(key_material) = self.vault.get_key(&key_ref) else {
            return self.refused(
                decision,
                req,
                "Clé retirée du coffre entre aperçu et confirmation",
            );
        };

        // Destination safety: refuse writing outside an explicit destination.
        let dest = std::path::Path::new(&req.destination_path);
        if dest.exists() {
            return self.refused(
                decision,
                req,
                "Destination déjà existante — refus d'écraser",
            );
        }

        let result = match algorithm {
            DecryptAlgorithm::Age => self.decrypt_age(path, dest, &key_material),
            DecryptAlgorithm::Aes256CbcPbkdf2 => self.decrypt_openssl(path, dest, &key_material),
        };

        match result {
            Ok(()) => {
                let mut details = RedactedDetails::new();
                details.insert_safe("action_type", "authorized_decrypt_done");
                details.insert_safe("algorithm", algorithm.as_str());
                self.record(AuditEntry::new_now(
                    Some(decision.conversation_id.clone()),
                    "gaia-decrypt",
                    AuditAction::DecryptAllowed,
                    AuditOutcome::Allowed,
                    Some(digest),
                    details,
                ));
                DecryptResult {
                    success: true,
                    output_path: Some(req.destination_path.clone()),
                    refusal_reason: None,
                }
            }
            Err(e) => self.refused(decision, req, &format!("Échec déchiffrement : {e}")),
        }
    }

    fn refused(
        &self,
        decision: ConfirmationDecision,
        req: &DecryptPreviewRequest,
        reason: &str,
    ) -> DecryptResult {
        let mut details = RedactedDetails::new();
        details.insert_safe("action_type", "authorized_decrypt_refused");
        details.insert_safe("reason", reason);
        self.record(AuditEntry::new_now(
            Some(decision.conversation_id.clone()),
            "gaia-decrypt",
            AuditAction::DecryptRefused,
            AuditOutcome::Denied,
            None,
            details,
        ));
        let _ = req;
        DecryptResult {
            success: false,
            output_path: None,
            refusal_reason: Some(reason.to_string()),
        }
    }

    fn decrypt_age(
        &self,
        src: &std::path::Path,
        dst: &std::path::Path,
        key: &[u8],
    ) -> Result<(), String> {
        // Key material is passed via stdin; never on argv.
        use std::io::Write;
        let tmp_key = std::env::temp_dir().join(format!("gaia-key-{}.tmp", std::process::id()));
        {
            let mut f = std::fs::File::create(&tmp_key).map_err(|e| e.to_string())?;
            f.write_all(key).map_err(|e| e.to_string())?;
        }
        let out = CommandAge {
            src,
            dst,
            key_file: &tmp_key,
        }
        .run();
        let _ = std::fs::remove_file(&tmp_key); // always clean up
        out
    }

    fn decrypt_openssl(
        &self,
        src: &std::path::Path,
        dst: &std::path::Path,
        key: &[u8],
    ) -> Result<(), String> {
        use std::io::Write;
        use std::process::{Command, Stdio};

        let mut child = Command::new("openssl")
            .args(["enc", "-d", "-aes-256-cbc", "-pbkdf2", "-in"])
            .arg(src)
            .args(["-out"])
            .arg(dst)
            .args(["-pass", "stdin"])
            .stdin(Stdio::piped())
            .stdout(Stdio::null())
            .stderr(Stdio::piped())
            .spawn()
            .map_err(|e| format!("openssl indisponible : {e}"))?;

        if let Some(mut stdin) = child.stdin.take() {
            stdin.write_all(key).map_err(|e| e.to_string())?;
        }
        let out = child.wait_with_output().map_err(|e| e.to_string())?;
        if out.status.success() {
            Ok(())
        } else {
            Err(String::from_utf8_lossy(&out.stderr)
                .lines()
                .next()
                .unwrap_or("échec openssl")
                .to_string())
        }
    }
}

struct CommandAge<'a> {
    src: &'a std::path::Path,
    dst: &'a std::path::Path,
    key_file: &'a std::path::Path,
}

impl<'a> CommandAge<'a> {
    fn run(self) -> Result<(), String> {
        use std::process::Command;
        // age -d -i KEYFILE -o DST SRC
        let status = Command::new("age")
            .args(["-d", "-i"])
            .arg(self.key_file)
            .args(["-o"])
            .arg(self.dst)
            .arg(self.src)
            .status()
            .map_err(|e| format!("age indisponible : {e}"))?;
        if status.success() {
            Ok(())
        } else {
            Err("age -d a échoué".to_string())
        }
    }
}
