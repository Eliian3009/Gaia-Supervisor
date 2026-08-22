//! Authorized decryption — strictly key-preexisting.
//!
//! A file can only be decrypted when a decryption key reference ALREADY
//! exists in the system credential store. There is no cracking, no PIN
//! bypass, no password recovery, no exfiltration path. The flow is:
//! preview (file, algorithm, destination) -> Trust=0 single-use token ->
//! decrypt to an explicit local destination. Everything else refuses.

use gaia_audit::{AuditAction, AuditEntry, AuditLogger, AuditOutcome, RedactedDetails};
use serde::{Deserialize, Serialize};

/// Supported algorithms — deliberately minimal and honest.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum DecryptAlgorithm {
    /// Age (x25519 / scrypt) encrypted files.
    Age,
    /// OpenSSL enc-compatible AES-256-CBC with PBKDF2.
    Aes256CbcPbkdf2,
}

impl DecryptAlgorithm {
    pub fn as_str(&self) -> &'static str {
        match self {
            DecryptAlgorithm::Age => "age",
            DecryptAlgorithm::Aes256CbcPbkdf2 => "aes-256-cbc-pbkdf2",
        }
    }

    pub fn detect(path: &std::path::Path) -> Option<Self> {
        // Age files start with the literal header "age-encryption.org/v1".
        if let Ok(head) = std::fs::read(path) {
            if head.starts_with(b"age-encryption.org/v1") {
                return Some(DecryptAlgorithm::Age);
            }
        }
        // OpenSSL "Salted__" prefix is the classic enc format.
        if let Ok(head) = std::fs::read(path) {
            if head.starts_with(b"Salted__") {
                return Some(DecryptAlgorithm::Aes256CbcPbkdf2);
            }
        }
        None
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DecryptPreviewRequest {
    pub file_path: String,
    pub destination_path: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DecryptPreview {
    pub file_path: String,
    pub file_size_bytes: Option<u64>,
    pub algorithm: Option<String>,
    pub destination_path: String,
    pub key_reference_present: bool,
    pub is_confirmable: bool,
    pub refusal_reason: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub struct DecryptResult {
    pub success: bool,
    pub output_path: Option<String>,
    pub refusal_reason: Option<String>,
}

/// Minimal key-source abstraction so tests can inject a fake vault while the
/// desktop wires the real OS credential store.
pub trait VaultKeySource: Send + Sync {
    /// Returns true when a usable decryption key exists for this reference.
    fn has_key(&self, key_ref: &str) -> bool;
    /// Returns the raw key material. Implementations must never log it.
    fn get_key(&self, key_ref: &str) -> Option<Vec<u8>>;
}

/// Wraps the chat credential store: keys live under a dedicated prefix so
/// chat API keys and decryption keys cannot collide.
pub struct PrefixedVaultKeySource<S: gaia_chat::credentials::CredentialStore> {
    store: S,
}

impl<S: gaia_chat::credentials::CredentialStore> PrefixedVaultKeySource<S> {
    pub fn new(store: S) -> Self {
        Self { store }
    }
}

const KEY_PREFIX: &str = "gaia-decrypt:";

impl<S: gaia_chat::credentials::CredentialStore> VaultKeySource for PrefixedVaultKeySource<S> {
    fn has_key(&self, key_ref: &str) -> bool {
        self.store
            .has_credential(&format!("{KEY_PREFIX}{key_ref}"))
            .unwrap_or(false)
    }

    fn get_key(&self, key_ref: &str) -> Option<Vec<u8>> {
        self.store
            .get_credential(&format!("{KEY_PREFIX}{key_ref}"))
            .ok()
            .flatten()
            .map(|s| s.into_bytes())
    }
}
